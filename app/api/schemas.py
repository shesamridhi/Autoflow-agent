from pydantic import BaseModel
from typing import List, Optional

class WorkflowRequest(BaseModel):
    workflow_type: str
    input_data: str

class StepLog(BaseModel):
    step: str
    tool: str
    output: str
    status: str

class WorkflowResponse(BaseModel):
    status: str
    steps: List[StepLog]
    approval_id: Optional[str] = None
    message: str

class ApprovalRequest(BaseModel):
    approved: bool
