import datetime
from typing import Optional, List
from pydantic import BaseModel, ConfigDict

class PatternCreate(BaseModel):
    name: str
    category: str
    intent: str
    structure: str
    when_to_use: str
    anti_patterns: Optional[str] = None
    tags: Optional[str] = None
    is_canonical: bool = True

class PatternResponse(BaseModel):
    id: str
    name: str
    category: str
    intent: str
    structure: str
    when_to_use: str
    anti_patterns: Optional[str] = None
    tags: Optional[str] = None
    is_canonical: bool
    created_at: datetime.datetime

    model_config = ConfigDict(from_attributes=True)
