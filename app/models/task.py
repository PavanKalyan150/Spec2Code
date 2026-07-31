import datetime
from sqlalchemy import Column, String, Text, Integer, DateTime, ForeignKey
from app.database import Base

class ProjectTask(Base):
    __tablename__ = "project_tasks"

    id = Column(String(36), primary_key=True, index=True)
    run_id = Column(String(36), ForeignKey("workflow_runs.id"), nullable=False, index=True)
    project_id = Column(String(36), ForeignKey("projects.id"), nullable=False, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    target_files = Column(Text, nullable=True)  # JSON or comma-separated list
    dependencies = Column(Text, nullable=True)  # JSON or comma-separated task IDs
    pattern_refs = Column(Text, nullable=True)  # JSON or comma-separated pattern names
    status = Column(String(50), default="pending")  # pending, in_progress, completed, failed
    order_index = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
