from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field

class PlanStepSchema(BaseModel):
    step_id: str
    title: str
    instruction: str
    status: str = "pending"
    confidence: float = 0.90
    locked: bool = False
    output_summary: Optional[str] = None

class ArtifactSectionSchema(BaseModel):
    section_id: str
    section_title: str
    content: str = ""
    locked: bool = False
    author_type: str = "agent"  # agent, user, hybrid

class StartSessionRequest(BaseModel):
    task_id: str
    participant_id: Optional[str] = None
    prompt: Optional[str] = None
    autonomy_mode: Optional[str] = "balanced"  # supervised, balanced, high

class StepEditRequest(BaseModel):
    session_id: str
    step_id: str
    title: Optional[str] = None
    instruction: Optional[str] = None
    status: Optional[str] = None

class StepLockRequest(BaseModel):
    session_id: str
    step_id: str
    locked: bool

class StepExpandRequest(BaseModel):
    session_id: str
    step_id: str

class StepReorderRequest(BaseModel):
    session_id: str
    step_ids: List[str]

class StepApprovalRequest(BaseModel):
    session_id: str
    step_id: str
    decision: str = "approved"  # approved, rejected
    feedback: Optional[str] = None

class ArtifactEditRequest(BaseModel):
    session_id: str
    section_id: str
    content: str

class AutonomyUpdateRequest(BaseModel):
    session_id: str
    mode: str  # supervised, balanced, high

class ReplanRequest(BaseModel):
    session_id: str
    instructions: str
