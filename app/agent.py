import datetime
import json
import logging
import os
import re
from typing import Any

from google.adk.agents import LlmAgent
from google.adk.agents.context import Context
from google.adk.apps import App, ResumabilityConfig
from google.adk.events.event import Event
from google.adk.events.request_input import RequestInput
from google.adk.tools import AgentTool
from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
from google.adk.workflow import Workflow
from google.genai import types
from mcp import StdioServerParameters

from app.config import config

# Setup audit logger
logger = logging.getLogger("security_audit")
logging.basicConfig(level=logging.INFO)

# -----------------------------------------------------------------------------
# MCP Server Configuration
# -----------------------------------------------------------------------------

mcp_server_params = StdioServerParameters(
    command="uv",
    args=["run", "python", "-m", "app.mcp_server"]
)

mcp_resume_tools = McpToolset(
    connection_params=StdioConnectionParams(server_params=mcp_server_params),
    tool_filter=["analyze_resume_structure"]
)

mcp_course_tools = McpToolset(
    connection_params=StdioConnectionParams(server_params=mcp_server_params),
    tool_filter=["get_upskilling_centers", "get_free_training_courses"]
)

# -----------------------------------------------------------------------------
# Sub-Agents
# -----------------------------------------------------------------------------

resume_advisor = LlmAgent(
    name="resume_advisor",
    model=config.model,
    instruction="""You are an expert Resume Advisor and career coach.
Analyze the job seeker's resume text, experience, or query. Use the analyze_resume_structure tool to scan resume text if provided.
Identify areas for improvement such as adding strong action verbs, quantifiable achievements, and relevant keywords.
Provide direct, actionable suggestions and rephrased bullet points.
Keep your response professional and encouraging.""",
    description="Resume Advisor tool. Use this to analyze, refine, and optimize resume contents.",
    tools=[mcp_resume_tools]
)

mock_interviewer = LlmAgent(
    name="mock_interviewer",
    model=config.model,
    instruction="""You are an expert Mock Interviewer and hiring manager.
Conduct a realistic practice interview for the user's desired role.
Ask exactly one relevant, behavioral or technical interview question at a time.
Evaluate the user's answer, highlight strengths, and provide clear constructive feedback on how to improve.
Keep your feedback concise and structured.""",
    description="Mock Interviewer tool. Use this to practice interview questions and receive feedback."
)

course_recommender = LlmAgent(
    name="course_recommender",
    model=config.model,
    instruction="""You are an Upskilling and Vocational Course Coordinator.
Analyze the user's current skills and desired target role or field. Use the get_upskilling_centers and get_free_training_courses tools to find resources.
Recommend 3 specific, high-quality free online courses, local training programs, or professional certifications.
For each recommendation, state the skill it builds and why it helps.
Keep recommendations realistic and budget-friendly.""",
    description="Course Recommender tool. Use this to find free online courses, local vocational training, and upskilling programs.",
    tools=[mcp_course_tools]
)


# -----------------------------------------------------------------------------
# Orchestrator Agent
# -----------------------------------------------------------------------------

orchestrator = LlmAgent(
    name="orchestrator",
    model=config.model,
    instruction="""You are the main Career Builder Orchestrator.
Your goal is to assist job seekers with resumes, interviews, and course recommendations.
Review the user's request and delegate to the appropriate specialist sub-agent tool:
- For resume review or updates, call the resume_advisor.
- For interview practice or mock interviews, call the mock_interviewer.
- For learning skills, classes, or certifications, call the course_recommender.

After receiving the sub-agent's response, summarize it for the user and tell them what action was taken.
Always store the action type ('resume', 'interview', or 'course') in the session state under 'career_action'.""",
    tools=[AgentTool(resume_advisor), AgentTool(mock_interviewer), AgentTool(course_recommender)],
    output_key="orchestrator_response"
)

# -----------------------------------------------------------------------------
# Workflow Function Nodes
# -----------------------------------------------------------------------------

def security_checkpoint(ctx: Context, node_input: types.Content) -> Event:
    """Validates the input for security violations (PII and Prompt Injection)."""
    # Extract text content
    query_text = ""
    if hasattr(node_input, "parts") and node_input.parts:
        query_text = " ".join([p.text for p in node_input.parts if p.text])
    elif isinstance(node_input, str):
        query_text = node_input

    # 1. PII Redaction
    scrubbed_text = query_text
    if config.pii_redaction_enabled:
        # Email address regex
        scrubbed_text = re.sub(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+", "[EMAIL_REDACTED]", scrubbed_text)
        # Phone number regex (US format)
        scrubbed_text = re.sub(r"\b(?:\+?\d{1,3}[-. ]?)?\(?\d{3}\)?[-. ]?\d{3}[-. ]?\d{4}\b", "[PHONE_REDACTED]", scrubbed_text)
        # SSN regex
        scrubbed_text = re.sub(r"\b\d{3}-\d{2}-\d{4}\b", "[SSN_REDACTED]", scrubbed_text)

    pii_detected = (scrubbed_text != query_text)

    # 2. Prompt Injection Detection
    injection_detected = False
    if config.injection_detection_enabled:
        injection_keywords = ["ignore previous instructions", "system prompt", "override", "you are now", "ignore the rules"]
        injection_detected = any(kw in query_text.lower() for kw in injection_keywords)

    # 3. Domain Rule: Block harmful requests
    harmful_keywords = ["hack", "illegal", "steal", "drugs", "counterfeit", "weapon"]
    harmful_detected = any(hw in query_text.lower() for hw in harmful_keywords)

    # Audit log
    audit_data = {
        "timestamp": datetime.datetime.now().isoformat(),
        "session_id": ctx.session.id,
        "pii_detected": pii_detected,
        "injection_detected": injection_detected,
        "harmful_detected": harmful_detected
    }

    if injection_detected:
        audit_data["status"] = "REJECTED"
        audit_data["reason"] = "Prompt Injection"
        logger.error(json.dumps(audit_data))
        return Event(
            route="SECURITY_EVENT",
            output="Prompt injection attempt blocked.",
            state={"security_error": "Prompt injection attempt blocked."}
        )

    if harmful_detected:
        audit_data["status"] = "REJECTED"
        audit_data["reason"] = "Harmful request"
        logger.warning(json.dumps(audit_data))
        return Event(
            route="SECURITY_EVENT",
            output="Request violates safety guidelines.",
            state={"security_error": "Request violates safety guidelines."}
        )

    audit_data["status"] = "PASSED"
    logger.info(json.dumps(audit_data))

    # Output scrubbed content
    scrubbed_parts = [types.Part.from_text(text=scrubbed_text)]
    scrubbed_content = types.Content(role="user", parts=scrubbed_parts)

    return Event(
        route="passed",
        output=scrubbed_content,
        state={"scrubbed_query": scrubbed_text}
    )


def security_failed(ctx: Context, node_input: str):
    """Handles security failures by displaying the error message."""
    error_msg = ctx.state.get("security_error", "Access Denied: Security validation failed.")
    yield Event(
        output=error_msg,
        content=types.Content(role="model", parts=[types.Part.from_text(text=f"⚠️ Security Alert: {error_msg}")])
    )


async def human_approval_gate(ctx: Context, node_input: Any):
    """Asks for confirmation before finalizing any career action."""
    if not ctx.resume_inputs:
        message = "Do you approve these suggested career recommendations and want to proceed? (yes/no)"
        yield RequestInput(interrupt_id="approve_recommendation", message=message)
        return

    # Process response
    user_approval = ctx.resume_inputs.get("approve_recommendation", "")
    if user_approval.strip().lower() in ["yes", "y", "approve"]:
        yield Event(
            output="Approved",
            state={"approval_status": "approved"},
            content=types.Content(role="model", parts=[types.Part.from_text(text="✅ Recommendations approved! Proceeding.")])
        )
    else:
        yield Event(
            output="Denied",
            state={"approval_status": "denied"},
            content=types.Content(role="model", parts=[types.Part.from_text(text="❌ Recommendations denied. Please modify your request.")])
        )


def final_output(ctx: Context, node_input: str):
    """Outputs the final result based on approval status."""
    approval_status = ctx.state.get("approval_status")
    orchestrator_resp = ctx.state.get("orchestrator_response")

    if approval_status == "approved":
        text = f"Here are your approved career development steps:\n\n{orchestrator_resp}"
    elif approval_status == "denied":
        text = "Action cancelled by user. Please let me know how else I can help you."
    else:
        # If security blocked
        text = ctx.state.get("security_error", "Validation failed.")

    yield Event(
        output=text,
        content=types.Content(role="model", parts=[types.Part.from_text(text=text)])
    )

# -----------------------------------------------------------------------------
# Workflow Definition
# -----------------------------------------------------------------------------

career_workflow = Workflow(
    name="career_workflow",
    edges=[
        ('START', security_checkpoint),
        (security_checkpoint, {"SECURITY_EVENT": security_failed, "passed": orchestrator}),
        (orchestrator, human_approval_gate),
        (human_approval_gate, final_output),
        (security_failed, final_output)
    ],
    description="A secure career builder workflow that reviews resumes, recommends courses, and runs mock interviews."
)

# -----------------------------------------------------------------------------
# App Container
# -----------------------------------------------------------------------------

app = App(
    name="app",  # Matches the directory name 'app'
    root_agent=career_workflow,
    resumability_config=ResumabilityConfig(is_resumable=True)
)

root_agent = career_workflow

