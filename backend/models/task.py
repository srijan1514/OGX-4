import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Text, Float, Index
from sqlalchemy.orm import relationship
from backend.core.database import Base
from backend.models.user import gen_uuid, utc_now

class Task(Base):
    __tablename__ = "tasks"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    category = Column(String(100), default="General", nullable=False)  # Architecture, Postmortem, Rollout, Engineering
    complexity = Column(Float, default=1.0, nullable=False)  # 1.0 (low) to 3.0 (high)
    status = Column(String(50), default="CREATED", nullable=False)  # CREATED, IN_PROGRESS, COMPLETED, FAILED, INTERRUPTED
    autonomy_mode = Column(String(50), default="balanced", nullable=False)  # supervised, balanced, high
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False)

    user = relationship("User", back_populates="tasks")
    agent_sessions = relationship("AgentSession", back_populates="task", cascade="all, delete-orphan")
    artifacts = relationship("Artifact", back_populates="task", cascade="all, delete-orphan")
    evaluations = relationship("EvaluationRecord", back_populates="task", cascade="all, delete-orphan")
    feedback = relationship("UserFeedback", back_populates="task", cascade="all, delete-orphan")
