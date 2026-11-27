from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, ConfigDict

class UserFeedbackCreate(BaseModel):
    task_id: str
    agent_session_id: str
    effort_score: float = Field(..., ge=1.0, le=7.0)
    trust_score: float = Field(..., ge=1.0, le=7.0)
    control_score: float = Field(..., ge=1.0, le=7.0)
    mental_demand: Optional[float] = Field(10.0, ge=1.0, le=20.0)
    temporal_demand: Optional[float] = Field(10.0, ge=1.0, le=20.0)
    frustration: Optional[float] = Field(10.0, ge=1.0, le=20.0)
    comments: Optional[str] = None

class UserFeedbackResponse(BaseModel):
    id: str
    task_id: str
    agent_session_id: str
    effort_score: float
    trust_score: float
    control_score: float
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

class AnalyticsSummaryResponse(BaseModel):
    task_completion_rate: float
    avg_completion_time_sec: float
    total_interventions: int
    approval_count: int
    rejection_count: int
    rollback_count: int
    plan_modification_count: int
    recovery_success_rate: float
    artifact_revision_count: int
    avg_effort_score: float
    avg_trust_score: float
    avg_control_score: float
    total_tasks: int
    active_sessions: int
