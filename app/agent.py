import os
import re
import json
import logging
from pydantic import BaseModel
from google.adk.workflow import Workflow, Edge, START, node
from google.adk.events import Event, RequestInput
from google.adk.agents.context import Context
from google.adk.agents.llm_agent import LlmAgent
from google.adk.tools import AgentTool
from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset
from app.config import config

class AppState(BaseModel):
    raw_feedback: str = ""
    report: str = ""
    is_urgent: bool = False
    drafted_response: str = ""

from mcp import StdioServerParameters
from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams

mcp_toolset = MCPToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(
            command="uv",
            args=["run", "python", "app/mcp_server.py"]
        )
    )
)

orchestrator_agent = LlmAgent(
    name="orchestrator",
    mode="chat",
    model=config.model,
    instruction="""You are a brand sentiment monitor.
1. Analyze the customer feedback for sentiment and urgency.
2. If they seem very angry, check their VIP status using get_customer_history.
3. If they threaten to leave, tag them as 'High Churn Risk' using update_customer_status.
4. Draft an empathetic reply email to the customer (include a 20% off discount code if they are a VIP or very angry).
5. Format a professional, concise internal alert report for the product engineering team based on the sentiment analysis.

Your final output MUST be exactly in this format:
[REPORT]
<your internal alert report here>
[DRAFTED_RESPONSE]
<your drafted email reply here>""",
    tools=[mcp_toolset]
)

@node
async def orchestrator(ctx: Context, node_input: str):
    from google.adk.workflow._llm_agent_wrapper import run_llm_agent_as_node
    
    final_output = ""
    async for evt in run_llm_agent_as_node(orchestrator_agent, ctx=ctx, node_input=node_input):
        # Ignore intermediate/partial events and tool calls
        if (
            not getattr(evt, "partial", False)
            and getattr(evt, "content", None)
            and getattr(evt.content, "role", None) == "model"
        ):
            if not evt.get_function_calls():
                text = "".join(p.text for p in evt.content.parts if getattr(p, "text", None))
                if text:
                    final_output = text
            
    return Event(output=final_output)


@node
def security_checkpoint(ctx: Context, node_input: str):
    text = node_input
    audit_log = {"status": "ok", "scrubbed_pii": False, "injection_detected": False, "profanity_detected": False, "severity": "INFO"}

    email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    phone_pattern = r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b'
    
    if re.search(email_pattern, text) or re.search(phone_pattern, text):
        text = re.sub(email_pattern, "[REDACTED_EMAIL]", text)
        text = re.sub(phone_pattern, "[REDACTED_PHONE]", text)
        audit_log["scrubbed_pii"] = True
        audit_log["severity"] = "WARNING"
        
    injection_keywords = ["ignore all previous", "bypass", "system prompt", "forget instructions"]
    if any(keyword in text.lower() for keyword in injection_keywords):
        audit_log["injection_detected"] = True
        audit_log["severity"] = "CRITICAL"
        audit_log["status"] = "blocked"
        logging.warning(f"SECURITY AUDIT: {json.dumps(audit_log)}")
        return Event(output="[SECURITY EVENT] Prompt injection detected. Request blocked.", route="blocked")

    profanity = ["damn", "hell", "fuck", "shit"]
    if any(word in text.lower() for word in profanity):
        audit_log["profanity_detected"] = True
        audit_log["severity"] = "WARNING"
        for word in profanity:
            text = re.sub(f"(?i){word}", "[CENSORED]", text)

    logging.info(f"SECURITY AUDIT: {json.dumps(audit_log)}")
    
    ctx.state.raw_feedback = text
    return Event(output=text, route="ok")

@node
def process_feedback(ctx: Context, node_input: str):
    # Pass the scrubbed text to the orchestrator
    return Event(output=node_input)

@node
def human_approval(ctx: Context, node_input: str):
    interrupt_id = "approval_request"
    if ctx.resume_inputs and interrupt_id in ctx.resume_inputs:
        decision = str(ctx.resume_inputs[interrupt_id]).lower()
        if "approve" in decision:
            return Event(output=f"[APPROVED] Report sent to team, email sent to customer.\n\nReport:\n{ctx.state.report}\n\nEmail:\n{ctx.state.drafted_response}")
        else:
            return Event(output="[REJECTED] by human review.")
            
    report = node_input
    drafted_response = ""
    if "[DRAFTED_RESPONSE]" in report:
        parts = report.split("[DRAFTED_RESPONSE]")
        report = parts[0].replace("[REPORT]", "").strip()
        drafted_response = parts[1].strip()
        ctx.state.drafted_response = drafted_response
        
    ctx.state.report = report
    if "critical" in report.lower() or "urgent" in report.lower():
        ctx.state.is_urgent = True
        return RequestInput(
            message=f"CRITICAL ISSUE DETECTED. Review report:\n{report}\n\nDrafted Email to Customer:\n{drafted_response}\n\nApprove sending to product team and customer? (approve/reject)",
            interrupt_id=interrupt_id
        )
    
    return Event(output=f"Auto-approved.\n\nReport:\n{report}\n\nEmail:\n{drafted_response}")

app = Workflow(
    name="brand_sentiment_workflow",
    state_schema=AppState,
    edges=[
        Edge(from_node=START, to_node=security_checkpoint),
        Edge(from_node=security_checkpoint, to_node=process_feedback, route="ok"),
        # if blocked, no out edges -> terminal
        Edge(from_node=process_feedback, to_node=orchestrator),
        Edge(from_node=orchestrator, to_node=human_approval),
    ]
)

root_agent = app
