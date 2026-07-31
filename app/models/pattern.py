import datetime
from sqlalchemy import Column, String, Text, Boolean, DateTime
from app.database import Base

class Pattern(Base):
    __tablename__ = "patterns"

    id = Column(String(36), primary_key=True, index=True)
    name = Column(String(255), unique=True, nullable=False)
    category = Column(String(100), nullable=False)
    intent = Column(Text, nullable=False)
    structure = Column(Text, nullable=False)
    when_to_use = Column(Text, nullable=False)
    anti_patterns = Column(Text, nullable=True)
    tags = Column(String(512), nullable=True)  # Comma separated
    is_canonical = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
