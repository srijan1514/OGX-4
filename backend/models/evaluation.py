import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Text, Float, Integer, Index
from sqlalchemy.orm import relationship
from backend.core.database import Base
from backend.models.user import gen_uuid, utc_now

class AutonomyConfig(Base):
    __tablename__ = "autonomy_configs"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    mode = Column(String(50), default="balanced", nullable=False)  # supervised, balanced, high
    max_consecutive_autonomous_steps = Column(Integer, default=3, nullable=False)
    require_approval_on_low_confidence = Column(Boolean, default=True, nullable=False)
    require_approval_on_risk = Column(Boolean, default=True, nullable=False)
    confidence_threshold = Column(Float, default=0.7, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False)

class EvaluationRecord(Base):
    __tablename__ = "evaluation_records"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    task_id = Column(String(36), ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False, index=True)
    agent_session_id = Column(String(36), ForeignKey("agent_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    condition = Column(String(50), default="VYRO-X", nullable=False)  # VYRO-X vs Baseline
    completion_time_sec = Column(Float, default=0.0, nullable=False)
    intervention_count = Column(Integer, default=0, nullable=False)
    approval_count = Column(Integer, default=0, nullable=False)
    rejection_count = Column(Integer, default=0, nullable=False)
    rollback_count = Column(Integer, default=0, nullable=False)
    plan_modification_count = Column(Integer, default=0, nullable=False)
    success = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    task = relationship("Task", back_populates="evaluations")
    agent_session = relationship("AgentSession", back_populates="evaluations")
    user = relationship("User", back_populates="evaluations")

class UserFeedback(Base):
    __tablename__ = "user_feedback"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    task_id = Column(String(36), ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False, index=True)
    agent_session_id = Column(String(36), ForeignKey("agent_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Core 1-7 evaluation dimensions (User Effort, Trust, Control)
    effort_score = Column(Float, nullable=False)   # 1 (low effort) to 7 (high effort)
    trust_score = Column(Float, nullable=False)    # 1 (low trust) to 7 (high trust)
    control_score = Column(Float, nullable=False)  # 1 (low control) to 7 (high control)
    
    # Optional NASA-TLX 1-20 dimensions
    mental_demand = Column(Float, default=10.0, nullable=False)
    temporal_demand = Column(Float, default=10.0, nullable=False)
    frustration = Column(Float, default=10.0, nullable=False)
    comments = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    task = relationship("Task", back_populates="feedback")
    agent_session = relationship("AgentSession", back_populates="feedback")
    user = relationship("User", back_populates="feedback")
