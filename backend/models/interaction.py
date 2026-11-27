import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Text, Float, Index
from sqlalchemy.orm import relationship
from backend.core.database import Base
from backend.models.user import gen_uuid, utc_now

class ExecutionEvent(Base):
    __tablename__ = "execution_events"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    agent_session_id = Column(String(36), ForeignKey("agent_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    step_id = Column(String(50), nullable=True)
    event_type = Column(String(50), nullable=False, index=True)  # task_start, step_start, step_generated, interrupt, resume, step_approved, rollback, task_complete, error
    payload_json = Column(Text, nullable=True)
    latency_ms = Column(Float, default=0.0, nullable=False)
    timestamp = Column(DateTime(timezone=True), default=utc_now, nullable=False, index=True)

    agent_session = relationship("AgentSession", back_populates="events")

class HumanInteraction(Base):
    __tablename__ = "human_interactions"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    agent_session_id = Column(String(36), ForeignKey("agent_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    step_id = Column(String(50), nullable=True)
    interaction_type = Column(String(50), nullable=False, index=True)  # edit_step, lock_step, expand_step, interrupt, resume, approve, reject, rollback, edit_artifact
    details_json = Column(Text, nullable=True)
    timestamp = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    agent_session = relationship("AgentSession", back_populates="interactions")

class Approval(Base):
    __tablename__ = "approvals"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    agent_session_id = Column(String(36), ForeignKey("agent_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    step_id = Column(String(50), nullable=False)
    decision = Column(String(20), nullable=False)  # approved, rejected
    feedback = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    agent_session = relationship("AgentSession", back_populates="approvals")
