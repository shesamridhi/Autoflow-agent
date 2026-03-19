from app.agents.email_triage import run_email_workflow, run_post_approval
from app.api.schemas import WorkflowResponse
import uuid

pending_approvals = {}

async def run_workflow(workflow_type, input_data):
    if workflow_type == "email_triage":
        result = run_email_workflow(input_data)
        steps = result["steps_log"]
        has_gate = any(s["status"] == "awaiting_human" for s in steps)
        if has_gate:
            approval_id = str(uuid.uuid4())
            pending_approvals[approval_id] = result
            return WorkflowResponse(status="awaiting_approval", steps=steps, approval_id=approval_id, message="Paused at human gate.")
        return WorkflowResponse(status="completed", steps=steps, message="Done.")
    return WorkflowResponse(status="error", steps=[], message=f"Unknown: {workflow_type}")

async def approve_workflow(approval_id):
    if approval_id not in pending_approvals:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Not found.")
    saved = pending_approvals.pop(approval_id)
    result = run_post_approval(saved)
    all_steps = saved["steps_log"] + result["steps_log"]
    return WorkflowResponse(status="completed", steps=all_steps, message="Completed after approval.")
