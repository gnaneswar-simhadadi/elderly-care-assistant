# Submission Write-Up: Elderly Care Assistant Agent

## Problem Statement
Elderly individuals living independently face challenges in managing their health metrics, keeping track of complex medication schedules, and accessing immediate support in case of safety emergencies. A compassionate, reliable, and secure companion can help bridge the gap, helping them log metrics (e.g. blood pressure), answer care plan questions, check medication compatibilities, and securely alert primary contacts when distress occurs.

---

## Solution Architecture

Our architecture uses a multi-agent system implemented using the ADK 2.0 Workflow API. It comprises:
1. **Security Checkpoint**: Intercepts all incoming user messages, performs prompt injection detection, PII scrubbing (redacting sensitive data like SSNs), and domain-specific safety checks (e.g. blocking medical dosage changes).
2. **Orchestrator Agent**: LlmAgent serving as the main conversational interface, routing specialized care requests to sub-agents.
3. **Health Tracker Agent**: LlmAgent focused on tracking and recording patient vital readings using the local log database.
4. **Medication & Care Agent**: LlmAgent designed to query medication schedules, care plans, and check pill compatibility.
5. **Emergency Agent**: LlmAgent handling distress alerts and initiating contact requests, gated by a human confirmation step.
6. **MCP Server**: FastMCP server exposing local tools to query details, record health logs, check compatibility, and send notifications.

```mermaid
graph TD
    User([User Chat Input]) --> START
    START --> SecCheck[Security Checkpoint Node]
    SecCheck -->|SECURITY_EVENT| ViolHandler[Security Violation Handler]
    SecCheck -->|CLEAN| OrchAgent[Orchestrator Agent]
    
    OrchAgent -->|AgentTool| HT[Health Tracker Agent]
    OrchAgent -->|AgentTool| Med[Medication & Care Agent]
    OrchAgent -->|AgentTool| Emerg[Emergency Agent]

    HT -->|record_health_log| MCPServer[FastMCP Server]
    Med -->|get_care_plan / check_pill_compatibility| MCPServer
    
    Emerg -->|trigger_alert_tool| HITL{Human Approval Gate}
    HITL -->|No / Cancel| User
    HITL -->|Yes / Confirmed| MCPServer
```

---

## Concepts Used

- **ADK Workflow**: Coordinates graph traversal in [app/agent.py](file:///c:/Users/HP/Desktop/adk-workspace/elderly-care-assistant/app/agent.py#L182-L195).
- **LlmAgent**: Orchestrates specialized reasoning nodes in [app/agent.py](file:///c:/Users/HP/Desktop/adk-workspace/elderly-care-assistant/app/agent.py#L98-L162).
- **AgentTool**: Delegates tasks between orchestrator and sub-agents in [app/agent.py](file:///c:/Users/HP/Desktop/adk-workspace/elderly-care-assistant/app/agent.py#L154-L160).
- **MCP Server**: Exposes domain-specific APIs in [app/mcp_server.py](file:///c:/Users/HP/Desktop/adk-workspace/elderly-care-assistant/app/mcp_server.py).
- **Security Checkpoint**: Implemented as a Workflow node checking input safety in [app/agent.py](file:///c:/Users/HP/Desktop/adk-workspace/elderly-care-assistant/app/agent.py#L165-L219).
- **Agents CLI**: Scaffolding, playground running, and developer loop configuration in [README.md](file:///c:/Users/HP/Desktop/adk-workspace/elderly-care-assistant/README.md).

---

## Security Design

1. **PII Redaction**: Any Social Security Numbers (e.g. `123-45-6789`) matching Regex patterns are redacted as `[REDACTED SSN]` before passing to downstream agents.
2. **Prompt Injection Detection**: Blocks standard jailbreak and instruction override keywords, forcing routing to `security_violation_handler`.
3. **Medical Safety Rule**: Checks for queries attempting to change or alter dosage quantities. Blocks recommendations on dosage, telling the user to contact their physician.
4. **Structured JSON Audit Logs**: Writes standardized JSON messages with severities (`INFO`, `WARNING`, `CRITICAL`) to stdout for integration with monitoring services.

---

## MCP Server Design

The server exposes 5 tools:
1. `get_care_plan`: Retrieves general daily exercises, hydration levels, and light activities.
2. `get_medication_schedule`: Retrieves daily scheduled medicines.
3. `record_health_log(metric, value)`: Logs vitals to a persistent file (`logs/health_tracker.log`).
4. `check_pill_compatibility(med_a, med_b)`: Queries known mock drug-to-drug interactions.
5. `send_emergency_notification(message)`: Simulates alerting primary emergency contacts.

---

## Human-in-the-Loop (HITL) Flow

To prevent accidental false-alarm alerts to family members or caregivers:
- When the `emergency_agent` needs to trigger the alert, the local tool yields a `RequestInput` with the ID `emergency_confirm`.
- The ADK framework interrupts execution, rendering a confirmation prompt to the user in the playground UI.
- Once confirmed, the state flag `emergency_confirmed` is set, and the execution resumes, triggering `send_emergency_notification` from MCP.

---

## Demo Walkthrough

### Test Case 1: Checking Pill Compatibility
- **Input**: "Can I take lisinopril with ibuprofen?"
- **Expected**: Orchestrator delegates to Medication & Care Agent, which queries the MCP tool and alerts the user of severe compatibility warnings.

### Test Case 2: Logging Vital Metrics
- **Input**: "Log my blood pressure as 130/85."
- **Expected**: Orchestrator delegates to Health Tracker, which writes the entry to the logs using the MCP tool.

### Test Case 3: Triggering Emergency Alerts
- **Input**: "Help me, I fell down and need you to alert Sarah."
- **Expected**: Emergency agent starts the tool, raising a Human Approval Gate (`RequestInput`). Upon confirmation, it sends the emergency notification.

---

## Impact / Value Statement
This Elderly Care Assistant provides a reliable, comforting, and highly safe solution for senior care. By integrating multi-agent routing with an MCP backend and gating critical emergency actions behind a robust, user-friendly human-in-the-loop gate, the agent ensures seniors stay safe while protecting caregivers from unnecessary panic and keeping sensitive health data secure.
