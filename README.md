# Career Builder: Vocational Helper & Career Coach Agent

An intelligent, secure, and multi-agent career helper application built using the **ADK 2.0 Graph-based Workflow API**. This agent is designed under the **Agents for Good** track to assist job seekers with resume reviews, practice mock interviews, and upskilling course recommendations.

---

## 🚀 Key Features

1. **Multi-Agent Collaboration**:
   - **Orchestrator Agent**: Seamlessly delegates user requests to specialized sub-agents.
   - **Resume Advisor Sub-Agent**: Analyzes resumes for achievements and actionable improvements.
   - **Mock Interviewer Sub-Agent**: Conducts realistic, technical/behavioral role-based practice interviews.
   - **Course Recommender Sub-Agent**: Recommends upskilling resources, professional certifications, and free courses.
2. **Custom Model Context Protocol (MCP) Server**:
   - `analyze_resume_structure`: Dynamically reviews resume headings, style, and structure.
   - `get_upskilling_centers`: Searches database for local upskilling centers based on zip codes.
   - `get_free_training_courses`: Recommends free online vocational classes based on skills.
3. **Security Gateways**:
   - **PII Scrubbing**: Automatic redaction of SSNs, emails, and phone numbers before LLM processing.
   - **Prompt Injection Guard**: Detects and blocks system override commands.
   - **Domain Safety Rules**: Rejects harmful or inappropriate content.
4. **Human-in-the-Loop Interrupts & Resumability**:
   - The workflow prompts the user via `RequestInput` for approval before final recommendations are displayed.
   - Session state is saved and restored automatically (`is_resumable=True`).

---

## 📁 Project Structure

```
career-builder/
├── app/                      # Core agent code
│   ├── agent.py              # Main Workflow graph & Specialized Agents
│   ├── agent_runtime_app.py  # Agent Runtime template wrapper
│   ├── config.py             # Agent configuration settings
│   ├── mcp_server.py         # Local python MCP server with custom tools
│   └── app_utils/            # Telemetry & type definitions
├── tests/                    # Unit and integration test suites
│   ├── conftest.py           # Local testing configuration & mocks
│   ├── unit/                 # Unit tests
│   └── integration/          # Integration tests
├── SUBMISSION_WRITEUP.md     # Track & Architectural Write-up
├── README.md                 # Project guide (This file)
├── pyproject.toml            # Dependencies and tools
└── .env                      # API keys and environment (not committed)
```

---

## 🛠️ Setup & Running Locally

### 1. Prerequisites
- Python 3.11+
- `uv` Python package manager

### 2. Configure Environment Variables
Create a `.env` file in the root directory:
```env
GOOGLE_API_KEY=AQ.your-api-key-here
GOOGLE_GENAI_USE_VERTEXAI=False
GEMINI_MODEL=gemini-2.5-flash
```

### 3. Install Dependencies
Run the following command to install the project dependencies:
```bash
uv sync
```

### 4. Run the local Playground
Start the interactive developer interface:
- **Windows (PowerShell)**:
  ```powershell
  uv run adk web app --host 127.0.0.1 --port 18081 --reload_agents
  ```
- **macOS / Linux**:
  ```bash
  make playground
  ```
Once running, open your browser and navigate to: **`http://localhost:18081`**

### 5. Running Tests
Run the unit and integration tests:
```bash
uv run pytest
```
