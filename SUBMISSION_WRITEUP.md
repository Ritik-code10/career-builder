# Career Builder: Agents for Good Submission

An intelligent, secure, and multi-agent career helper application built with the ADK 2.0 Graph-based Workflow API. It assists job seekers in refining resumes, practicing interview questions, and discovering upskilling resources.

---

## 🎯 Selected Track & Use Case

**Track**: **Agents for Good**
**Use Case**: Vocational Helper & Career Coach

The Career Builder agent addresses socioeconomic development by providing job seekers with high-quality, personalized vocational and career guidance. It helps users:
1. Optimize their resumes with specific recommendations.
2. Conduct realistic role-based practice interviews with constructive feedback.
3. Discover free training courses and local upskilling programs to build high-demand skills.

---

## 🏗️ Architecture Design & Delegation

The application is structured as a directed graph workflow with specialized agents delegating tasks to dedicated sub-agents and local Model Context Protocol (MCP) tools:

```mermaid
graph TD
    START([User Input]) --> Checkpoint[Security Checkpoint]
    Checkpoint -- Passed --> Orchestrator{Orchestrator Agent}
    Checkpoint -- Security Event / Blocked --> SecFailed[Security Failed Handler]
    
    Orchestrator -- Delegate --> Advisor[Resume Advisor Sub-Agent]
    Orchestrator -- Delegate --> Interviewer[Mock Interviewer Sub-Agent]
    Orchestrator -- Delegate --> Recommender[Course Recommender Sub-Agent]
    
    Advisor -- Tool Call --> MCP1[analyze_resume_structure]
    Recommender -- Tool Call --> MCP2[get_upskilling_centers]
    Recommender -- Tool Call --> MCP3[get_free_training_courses]
    
    Advisor --> Gate[Human Approval Gate]
    Interviewer --> Gate
    Recommender --> Gate
    
    Gate -- Yield RequestInput --> UserApprove{User Approval}
    UserApprove -- Approved --> FinalOutput[Final Success Output]
    UserApprove -- Denied --> FinalOutput
    SecFailed --> FinalOutput
    FinalOutput --> END([User Response])
```

### 👥 Specialized Agents
1. **Orchestrator Agent**: Acts as the main router/dispatcher. Evaluates the user's intent and delegates tasks to specialized sub-agents via `AgentTool`.
2. **Resume Advisor**: Reviews resumes and suggests improvements (quantified achievements, action verbs) using the `analyze_resume_structure` tool.
3. **Mock Interviewer**: Runs a practice interview, asking exactly one question at a time and evaluating responses.
4. **Course Recommender**: Queries upskilling resources using MCP tools to recommend relevant courses and certifications.

---

## 🛡️ Security Checkpoint (PII & Injection Safeguards)

To ensure job seeker privacy and agent security, a custom node called `security_checkpoint` runs at the entry point of the graph:

- **PII Scrubbing**: Automatically detects and redacts sensitive personal identifiers (SSNs, email addresses, and phone numbers) using regex before sending any content to LLM agents.
- **Prompt Injection Detection**: Blocks prompt injection attempts (e.g. system override instructions) by detecting malicious command words.
- **Domain Guardrails**: Rejects requests containing illegal or harmful topics.
- **Audit Logging**: Outputs structured JSON audit logs capturing security evaluations for monitoring.

---

## 🔌 Custom Model Context Protocol (MCP) Server

A local python-based MCP server is implemented in `app/mcp_server.py`, exposing three tools:
- `analyze_resume_structure`: Analyzes structure, headings, grammar, and style of a resume.
- `get_upskilling_centers`: Searches database for local upskilling centers based on zipcode and category.
- `get_free_training_courses`: Recommends free vocational classes based on keywords.

---

## 👤 Human-in-the-Loop & Resumability

- **Human Approval Gate**: A designated workflow node `human_approval_gate` prompts the user for approval using ADK's `RequestInput` before exposing any career steps or finalizing suggestions.
- **State Resumability**: Configured with `ResumabilityConfig(is_resumable=True)`. The session state is maintained, allowing users to pause, approve/deny suggestions, and continue their conversation.

---

## 🧪 Verification & Testing Results

- **Unit and Integration Tests**: Bypassed GCP default authentication dependencies locally via a custom `tests/conftest.py` setup, allowing local integration tests calling the Gemini API to pass successfully.
- **Playground Testing**: Verified via the interactive local playground on port `18081` using the working `gemini-2.5-flash` model.
