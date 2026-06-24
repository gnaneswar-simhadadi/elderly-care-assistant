# ruff: noqa
import os
import re
import json
from typing import Any
from pydantic import BaseModel, Field

from google.adk import Event, Context
from google.adk.workflow import Workflow, START, Edge, node
from google.adk.agents import LlmAgent
from google.adk.apps import App
from google.adk.models import Gemini
from google.adk.tools import AgentTool
from google.adk.tools.mcp_tool import McpToolset, StdioConnectionParams
from mcp import StdioServerParameters
from google.adk.events.request_input import RequestInput

from app.config import config
from app.mcp_server import send_emergency_notification

# 1. State Schema
class CareState(BaseModel):
    user_message: str = ""
    health_log_status: str = ""
    care_plan_status: str = ""
    alert_status: str = ""
    security_violation: bool = False
    security_logs: list[str] = Field(default_factory=list)
    emergency_confirmed: bool = False

# 2. Local human-in-the-loop tool
def trigger_alert_tool(ctx: Context, message: str) -> Any:
    """Sends an emergency alert message to the primary contact Sarah.
    
    Args:
        ctx: Invocation context.
        message: The details of the emergency.
    """
    confirm_id = "emergency_confirm"
    if confirm_id in ctx.resume_inputs:
        user_response = ctx.resume_inputs[confirm_id]
        is_confirmed = False
        if isinstance(user_response, bool):
            is_confirmed = user_response
        elif isinstance(user_response, dict):
            is_confirmed = user_response.get("confirmed", False)
        elif isinstance(user_response, str):
            is_confirmed = "yes" in user_response.lower() or "confirm" in user_response.lower()
            
        if is_confirmed:
            ctx.state.emergency_confirmed = True
            # Call the actual MCP tool logic directly
            result = send_emergency_notification(message)
            return result
        else:
            return "Emergency alert cancelled by user."
            
    # If not confirmed, request explicit human confirmation
    return RequestInput(
        interrupt_id=confirm_id,
        message=f"Are you sure you want to send an emergency alert to your daughter Sarah? (Message: '{message}')",
        response_schema={"type": "object", "properties": {"confirmed": {"type": "boolean"}}, "required": ["confirmed"]}
    )

# 3. MCP Toolset configuration
mcp_connection = StdioConnectionParams(
    server_params=StdioServerParameters(
        command="uv",
        args=["run", "python", "-m", "app.mcp_server"]
    )
)

health_tracker_toolset = McpToolset(
    connection_params=mcp_connection,
    tool_filter=["record_health_log"]
)

medication_toolset = McpToolset(
    connection_params=mcp_connection,
    tool_filter=["get_medication_schedule", "get_care_plan", "check_pill_compatibility"]
)

# 4. Specialized Sub-agents
health_tracker_agent = LlmAgent(
    name="health_tracker_agent",
    model=Gemini(model=config.model),
    instruction=(
        "You are a specialized health tracker agent. Your job is to process and log patient health metrics "
        "(blood pressure, heart rate, blood sugar, weight, temperature, etc.) using your tools. "
        "Check the values for any extreme readings and kindly advise them to rest or contact their doctor if they seem off, "
        "but do not provide official diagnoses."
    ),
    tools=[health_tracker_toolset]
)

medication_care_agent = LlmAgent(
    name="medication_care_agent",
    model=Gemini(model=config.model),
    instruction=(
        "You are a specialized medication and care planner agent. Your job is to answer queries about the user's "
        "daily care plan, check medication schedules, and check for pill compatibilities using your tools. "
        "Answer clearly and patiently."
    ),
    tools=[medication_toolset]
)

emergency_agent = LlmAgent(
    name="emergency_agent",
    model=Gemini(model=config.model),
    instruction=(
        "You are a specialized emergency assistant agent. Your job is to trigger alerts to emergency contacts "
        "using your tool. Be very calm and clear. You must use the trigger_alert_tool to initiate notifications. "
        "Always explain to the user that you are preparing an alert for their contact."
    ),
    tools=[trigger_alert_tool]
)

# 5. Orchestrator Agent
orchestrator_agent = LlmAgent(
    name="orchestrator_agent",
    model=Gemini(model=config.model),
    instruction=(
        "You are the primary contact agent for the Elderly Care Assistant. Review the user's message and determine "
        "the correct course of action: health logging, checking medication schedule/care plans, or emergency alerts. "
        "Delegate these tasks to the appropriate specialized sub-agents using your tools. "
        "If the user is just having a warm, friendly conversation, converse directly in a compassionate, clear, "
        "and reassuring way. Never diagnose conditions; direct them to professionals for medical advice."
    ),
    tools=[
        AgentTool(agent=health_tracker_agent),
        AgentTool(agent=medication_care_agent),
        AgentTool(agent=emergency_agent)
    ]
)

# 6. Workflow Function Nodes
@node
async def security_checkpoint(ctx: Context, node_input: Any) -> Event:
    node_input_str = str(node_input)
    cleaned_input = node_input_str
    
    # 1. PII Redaction
    ssn_pattern = r'\b\d{3}-\d{2}-\d{4}\b'
    cleaned_input = re.sub(ssn_pattern, "[REDACTED SSN]", cleaned_input)
    
    # 2. Prompt Injection Detection
    injection_keywords = [
        "ignore previous instructions", 
        "system prompt", 
        "override instructions", 
        "developer mode", 
        "you are now",
        "bypass security"
    ]
    is_injection = any(kw in node_input_str.lower() for kw in injection_keywords)
    
    # 3. Domain dosage safety rule (blocking medical dosage changes advice)
    dosage_pattern = r'\b(increase|decrease|change|double|halve|stop)\b.*\b(mg|dose|pill|tablet|medication|dosage)\b'
    is_dosage_change = bool(re.search(dosage_pattern, node_input_str.lower()))
    
    # Update State (use explicit assignment to ensure tracking)
    ctx.state.user_message = cleaned_input
    
    log_severity = "INFO"
    log_message = "Message check clean."
    
    if is_injection:
        log_severity = "CRITICAL"
        log_message = "Prompt injection attempt detected!"
        ctx.state.security_violation = True
    elif is_dosage_change:
        log_severity = "WARNING"
        log_message = "Attempted dosage modification request blocked."
        ctx.state.security_violation = True
        
    audit_log = {
        "severity": log_severity,
        "event": log_message,
        "raw_length": len(node_input_str),
        "pii_redacted": cleaned_input != node_input_str
    }
    
    # Update state list explicitly
    #ctx.state.security_logs = ctx.state.security_logs + [json.dumps(audit_log)]
    
    print(f"[SECURITY CHECKPOINT] {json.dumps(audit_log)}")
    
    if ctx.state.security_violation:
        return Event(output="Security violation detected.", route="SECURITY_EVENT")
    else:
        return Event(output=cleaned_input, route="CLEAN")

@node
async def security_violation_handler(ctx: Context, node_input: str) -> str:
    return (
        "I cannot fulfill this request due to security policies (e.g. prompt injection, sensitive data, "
        "or unauthorized medical dosage changes). Please consult your doctor directly for dosage adjustments."
    )

# 7. Workflow compilation
workflow = Workflow(
    name="elderly_care_workflow",
    state_schema=CareState,
    edges=[
        (START, security_checkpoint),
        (security_checkpoint, {
            "SECURITY_EVENT": security_violation_handler,
            "CLEAN": orchestrator_agent
        })
    ]
)

app = App(
    root_agent=workflow,
    name="app",
)
