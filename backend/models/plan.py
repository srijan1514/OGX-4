import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Text, Integer, Float, Index
from sqlalchemy.orm import relationship
from backend.core.database import Base
from backend.models.user import gen_uuid, utc_now

class Plan(Base):
    __tablename__ = "plans"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    agent_session_id = Column(String(36), ForeignKey("agent_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    version = Column(Integer, default=1, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    agent_session = relationship("AgentSession", back_populates="plans")
    steps = relationship("PlanStep", back_populates="plan", cascade="all, delete-orphan", order_by="PlanStep.step_index")

class PlanStep(Base):
    __tablename__ = "plan_steps"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    plan_id = Column(String(36), ForeignKey("plans.id", ondelete="CASCADE"), nullable=False, index=True)
    step_key = Column(String(50), nullable=False)  # e.g., "step_1"
    step_index = Column(Integer, nullable=False)
    title = Column(String(255), nullable=False)
    instruction = Column(Text, nullable=False)
    status = Column(String(50), default="pending", nullable=False)  # pending, in_progress, completed, failed, paused, skipped
    confidence = Column(Float, default=0.9, nullable=False)
    locked = Column(Boolean, default=False, nullable=False)
    output_summary = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False)

    plan = relationship("Plan", back_populates="steps")

    __table_args__ = (
        Index("ix_plan_steps_plan_step_key", "plan_id", "step_key"),
    )
