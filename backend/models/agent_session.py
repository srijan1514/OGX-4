import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Text, Integer, Float, Index
from sqlalchemy.orm import relationship
from backend.core.database import Base
from backend.models.user import gen_uuid, utc_now

class AgentSession(Base):
    __tablename__ = "agent_sessions"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    task_id = Column(String(36), ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    status = Column(String(50), default="CREATED", nullable=False)  # CREATED, PLANNING, READY, RUNNING, PAUSED, AWAITING_APPROVAL, INTERRUPTED, FAILED, COMPLETED, ROLLING_BACK
    active_step_id = Column(String(50), nullable=True)
    override_count = Column(Integer, default=0, nullable=False)
    require_approval = Column(Boolean, default=False, nullable=False)
    autonomy_mode = Column(String(50), default="balanced", nullable=False)  # supervised, balanced, high
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False)

    # Relationships
    task = relationship("Task", back_populates="agent_sessions")
    user = relationship("User", back_populates="agent_sessions")
    plans = relationship("Plan", back_populates="agent_session", cascade="all, delete-orphan")
    checkpoints = relationship("Checkpoint", back_populates="agent_session", cascade="all, delete-orphan")
    events = relationship("ExecutionEvent", back_populates="agent_session", cascade="all, delete-orphan")
    interactions = relationship("HumanInteraction", back_populates="agent_session", cascade="all, delete-orphan")
    approvals = relationship("Approval", back_populates="agent_session", cascade="all, delete-orphan")
    artifacts = relationship("Artifact", back_populates="agent_session", cascade="all, delete-orphan")
    evaluations = relationship("EvaluationRecord", back_populates="agent_session", cascade="all, delete-orphan")
    feedback = relationship("UserFeedback", back_populates="agent_session", cascade="all, delete-orphan")
