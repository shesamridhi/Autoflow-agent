from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from app.api.schemas import WorkflowRequest, WorkflowResponse, ApprovalRequest
from app.core.runner import run_workflow, approve_workflow
import uvicorn

app = FastAPI(title="AutoFlow Agent", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

@app.get("/")
def root():
    return {"status": "online", "service": "AutoFlow Agent"}

@app.post("/run", response_model=WorkflowResponse)
async def run(request: WorkflowRequest):
    result = await run_workflow(request.workflow_type, request.input_data)
    return result

@app.post("/approve/{approval_id}", response_model=WorkflowResponse)
async def approve(approval_id: str, request: ApprovalRequest):
    if not request.approved:
        return WorkflowResponse(status="rejected", steps=[], message="Rejected.")
    result = await approve_workflow(approval_id)
    return result

@app.get("/workflows")
def list_workflows():
    return {"workflows": ["email_triage", "invoice_processing", "lead_qualification"]}

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8001, reload=True)
