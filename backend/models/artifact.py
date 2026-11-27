import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Text, Integer, Index
from sqlalchemy.orm import relationship
from backend.core.database import Base
from backend.models.user import gen_uuid, utc_now

class Artifact(Base):
    __tablename__ = "artifacts"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    task_id = Column(String(36), ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False, index=True)
    agent_session_id = Column(String(36), ForeignKey("agent_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(255), nullable=False)
    content = Column(Text, default="", nullable=False)
    current_version = Column(Integer, default=1, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False)

    task = relationship("Task", back_populates="artifacts")
    agent_session = relationship("AgentSession", back_populates="artifacts")
    revisions = relationship("ArtifactRevision", back_populates="artifact", cascade="all, delete-orphan", order_by="ArtifactRevision.version_num.desc()")

class ArtifactRevision(Base):
    __tablename__ = "artifact_revisions"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    artifact_id = Column(String(36), ForeignKey("artifacts.id", ondelete="CASCADE"), nullable=False, index=True)
    version_num = Column(Integer, nullable=False)
    content = Column(Text, nullable=False)
    section_id = Column(String(50), nullable=True)
    author_type = Column(String(50), default="agent", nullable=False)  # agent, user, hybrid
    author_id = Column(String(36), nullable=True)
    change_summary = Column(String(255), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    artifact = relationship("Artifact", back_populates="revisions")

    __table_args__ = (
        Index("ix_artifact_revs_artifact_ver", "artifact_id", "version_num"),
    )
