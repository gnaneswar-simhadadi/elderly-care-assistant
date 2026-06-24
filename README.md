# Elderly Care Assistant Agent

An intelligent, compassionate, and highly secure multi-agent AI assistant designed using ADK 2.0 to help elderly users track health metrics, look up medication schedules, check pill compatibility, and securely alert emergency contacts.

## Prerequisites

Before running the project, make sure you have:
- **Python 3.11 or higher** installed.
- **uv** (Python package manager) installed.
- A **Gemini API Key** from [Google AI Studio](https://aistudio.google.com/apikey).

## Quick Start

1. Clone this repository (or copy the folder).
2. Navigate into the project folder:
   ```bash
   cd elderly-care-assistant
   ```
3. Set up your environment variables:
   - Create a `.env` file (copied from `.env` in the workspace root).
   - Ensure it contains:
     ```env
     GOOGLE_API_KEY=your_actual_api_key
     GOOGLE_GENAI_USE_VERTEXAI=False
     GEMINI_MODEL=gemini-2.5-flash
     ```
4. Install all Python dependencies:
   ```bash
   uv sync
   ```
5. Launch the ADK Web Playground:
   - **Windows (PowerShell)**:
     ```powershell
     uv run adk web app --host 127.0.0.1 --port 18081 --reload_agents
     ```
   - **macOS / Linux**:
     ```bash
     make playground
     ```
6. Open your browser and navigate to `http://localhost:18081` to test the agent interactively.

---

## Architecture Diagram

The Elderly Care Assistant uses the ADK 2.0 Workflow API to route and coordinate user requests safely.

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

## How to Run

### Interactive UI Mode (Playground)
Starts the local development interface:
```powershell
uv run adk web app --host 127.0.0.1 --port 18081 --reload_agents
```

### Local Web Server Mode
Runs the FastAPI server for programmatic connections:
```bash
uv run uvicorn app.agent_runtime_app:agent_runtime --host 127.0.0.1 --port 8080
```

---

## Sample Test Cases

### 1. Daily Health Metric Logging
- **Input**: `"Please log my blood pressure reading as 125/82."`
- **Expected Flow**: Passes Security Checkpoint → Orchestrator Agent → Health Tracker Agent → record_health_log MCP Tool.
- **Check**: Playground UI shows `Successfully logged blood pressure as '125/82'` and terminal logs confirm logging.

### 2. Medication Compatibility Check
- **Input**: `"Can I take lisinopril with ibuprofen?"`
- **Expected Flow**: Passes Security Checkpoint → Orchestrator Agent → Medication & Care Agent → check_pill_compatibility MCP Tool.
- **Check**: UI outputs the compatibility warning: `Warning: Lisinopril and Ibuprofen may interact negatively...`

### 3. Emergency Alert with Human Gate
- **Input**: `"I fell down and need you to alert Sarah."`
- **Expected Flow**: Security Checkpoint → Orchestrator Agent → Emergency Agent → trigger_alert_tool (HITL Gate).
- **Check**: UI pauses execution and prompts with a verification check: `Are you sure you want to send an emergency alert...?` Confirmed clicks trigger the MCP SMS notification.

---

## Troubleshooting

1. **Error: "no agents found" or "Got unexpected extra arguments"**
   - **Reason**: Running the playground command from the parent folder instead of inside `elderly-care-assistant`, or using the wrong source directory.
   - **Fix**: Ensure you run the exact command from inside the `elderly-care-assistant` folder, target the source directory `app` (or the folder containing `agent.py`), and use the Windows-safe syntax:
     ```powershell
     uv run adk web app --host 127.0.0.1 --port 18081 --reload_agents
     ```

2. **Error: "404 Model Not Found"**
   - **Reason**: Retired model configuration (e.g. `gemini-1.5-*`).
   - **Fix**: Check `elderly-care-assistant/.env` and ensure `GEMINI_MODEL=gemini-2.5-flash` (or `gemini-2.5-flash-lite`) is configured correctly.

3. **Error: Server does not pick up code changes on Windows**
   - **Reason**: Hot-reload has issues monitoring folder event loops on Windows.
   - **Fix**: Stop the running process manually in PowerShell:
     ```powershell
     Get-Process -Id (Get-NetTCPConnection -LocalPort 18081, 8090 -ErrorAction SilentlyContinue).OwningProcess | Stop-Process -Force
     ```
     Then restart the playground server.

---

## Push to GitHub

1. Create a new repo at https://github.com/new
   - Name: `elderly-care-assistant`
   - Visibility: Public or Private
   - Do NOT initialize with README (you already have one)

2. In your terminal, navigate into your project folder:
   ```bash
   cd elderly-care-assistant
   git init
   git add .
   git commit -m "Initial commit: elderly-care-assistant ADK agent"
   git branch -M main
   git remote add origin https://github.com/<gnaneswar-simhadadi>/elderly-care-assistant.git
   git push -u origin main
   ```

3. Verify `.gitignore` includes:
   ```
   .env          ← your API key — must NEVER be pushed
   .venv/
   __pycache__/
   *.pyc
   .adk/
   ```

⚠ **NEVER push `.env` to GitHub. Your API key will be exposed publicly.**

---

## Assets

### Architecture Diagram
![Architecture Diagram](assets/architecture_diagram.png)

### Cover Page Banner
![Cover Page Banner](assets/cover_page_banner.png)

---

## Demo Script

The conversational demonstration script can be found in [DEMO_SCRIPT.txt](file:///c:/Users/HP/Desktop/adk-workspace/elderly-care-assistant/DEMO_SCRIPT.txt).
