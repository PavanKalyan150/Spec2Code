import datetime
from sqlalchemy import Column, String, Text, DateTime, ForeignKey
from app.database import Base

class WorkflowRun(Base):
    __tablename__ = "workflow_runs"

    id = Column(String(36), primary_key=True, index=True)
    project_id = Column(String(36), ForeignKey("projects.id"), nullable=False, index=True)
    workflow_type = Column(String(50), nullable=False)  # requirements, planning, codegen
    status = Column(String(50), default="queued")  # queued, running, paused, completed, failed
    checkpoint_id = Column(String(255), nullable=True)
    result_artifact = Column(Text, nullable=True)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)
