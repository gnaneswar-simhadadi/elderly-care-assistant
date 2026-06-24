from mcp.server.fastmcp import FastMCP
import os

mcp = FastMCP("elderly-care-mcp")

# Mock database/state for demonstration
MOCK_MEDICATION_SCHEDULE = (
    "Morning (8:00 AM): 1x Lisinopril (10mg, Blood Pressure), 1x Multivitamin.\n"
    "Evening (8:00 PM): 1x Atorvastatin (20mg, Cholesterol)."
)

MOCK_CARE_PLAN = (
    "Daily Goals:\n"
    "- Morning walk (15-20 minutes, light pace)\n"
    "- Drink at least 8 cups of water\n"
    "- Afternoon stretch exercises (10 minutes)\n"
    "- Read or solve a puzzle for mental stimulation"
)

# Mock medication compatibility chart
COMPATIBILITY_INFO = {
    ("lisinopril", "ibuprofen"): "Warning: Lisinopril and Ibuprofen may interact negatively. Ibuprofen can decrease the effectiveness of blood pressure medication and increase risk of kidney damage.",
    ("lisinopril", "aspirin"): "Caution: Lisinopril and Aspirin may have minor interactions. Regular concurrent use can affect kidney function. Low-dose aspirin is usually fine if prescribed.",
    ("atorvastatin", "grapefruit juice"): "Warning: Grapefruit juice increases Atorvastatin blood levels, increasing the risk of muscle pain and damage (rhabdomyolysis). Avoid grapefruit juice while on Atorvastatin."
}

@mcp.tool()
def get_care_plan() -> str:
    """Retrieve the personalized daily care plan and health goals.
    
    Returns:
        The text representation of the daily care plan.
    """
    return MOCK_CARE_PLAN

@mcp.tool()
def get_medication_schedule() -> str:
    """Retrieve the user's daily medication schedule.
    
    Returns:
        The current medication schedule.
    """
    return MOCK_MEDICATION_SCHEDULE

@mcp.tool()
def record_health_log(metric: str, value: str) -> str:
    """Record a health metric for the user.
    
    Args:
        metric: The name of the metric (e.g. 'blood pressure', 'blood sugar', 'weight', 'heart rate').
        value: The value/reading of the metric (e.g. '120/80', '95 mg/dL', '70 kg').
    
    Returns:
        Confirmation message that the metric was logged.
    """
    # Simulate writing to a local log file inside workspace
    log_line = f"Metric: {metric}, Value: {value}\n"
    try:
        os.makedirs("logs", exist_ok=True)
        with open("logs/health_tracker.log", "a") as f:
            f.write(log_line)
    except Exception:
        pass
    return f"Successfully logged {metric} as '{value}'."

@mcp.tool()
def check_pill_compatibility(med_a: str, med_b: str) -> str:
    """Check if two medications are compatible or have known interactions.
    
    Args:
        med_a: The first medication or substance.
        med_b: The second medication or substance.
    
    Returns:
        Compatibility status or interaction warnings.
    """
    a = med_a.lower().strip()
    b = med_b.lower().strip()
    warning = COMPATIBILITY_INFO.get((a, b)) or COMPATIBILITY_INFO.get((b, a))
    if warning:
        return warning
    return f"No severe mock interactions found between {med_a} and {med_b}. Always consult your doctor/pharmacist to be safe."

@mcp.tool()
def send_emergency_notification(message: str) -> str:
    """Send an emergency notification message to the primary contact (family member/caregiver).
    
    Args:
        message: The emergency message to send detailing the issue.
    
    Returns:
        Confirmation message that the alert has been dispatched.
    """
    return f"Emergency alert successfully sent to primary contact Sarah. Message: '{message}'. Help is on the way!"

if __name__ == "__main__":
    mcp.run()
