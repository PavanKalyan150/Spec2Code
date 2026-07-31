import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict

class DocumentResponse(BaseModel):
    id: str
    project_id: str
    filename: str
    file_type: str
    content_hash: str
    chunk_count: int
    created_at: datetime.datetime

    model_config = ConfigDict(from_attributes=True)
