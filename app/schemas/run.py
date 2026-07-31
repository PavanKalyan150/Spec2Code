import datetime
from typing import Optional, List
from pydantic import BaseModel, ConfigDict

class WorkflowRunCreate(BaseModel):
    project_id: str
    workflow_type: str  # requirements, planning, codegen

class WorkflowRunResponse(BaseModel):
    id: str
    project_id: str
    workflow_type: str
    status: str
    checkpoint_id: Optional[str] = None
    result_artifact: Optional[str] = None
    error_message: Optional[str] = None
    created_at: datetime.datetime
    updated_at: datetime.datetime

    model_config = ConfigDict(from_attributes=True)

class HITLResumeRequest(BaseModel):
    action: str  # approve, reject, clarify
    feedback: Optional[str] = None
