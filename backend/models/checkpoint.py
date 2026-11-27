import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Text, Integer, Index
from sqlalchemy.orm import relationship
from backend.core.database import Base
from backend.models.user import gen_uuid, utc_now

class Checkpoint(Base):
    __tablename__ = "checkpoints"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    agent_session_id = Column(String(36), ForeignKey("agent_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    checkpoint_num = Column(Integer, nullable=False)
    status_snapshot = Column(String(50), nullable=False)
    active_step_id = Column(String(50), nullable=True)
    override_count = Column(Integer, default=0, nullable=False)
    require_approval = Column(Boolean, default=False, nullable=False)
    plan_state_json = Column(Text, nullable=False)      # JSON list of steps
    artifact_state_json = Column(Text, nullable=False)  # JSON dict of artifact sections
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    agent_session = relationship("AgentSession", back_populates="checkpoints")

    __table_args__ = (
        Index("ix_checkpoints_session_num", "agent_session_id", "checkpoint_num"),
    )
