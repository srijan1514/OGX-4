from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, ConfigDict

class TaskBase(BaseModel):
    title: str = Field(..., min_length=3, max_length=255)
    description: str = Field(..., min_length=5)
    category: Optional[str] = "General"
    complexity: Optional[float] = 1.0
    autonomy_mode: Optional[str] = "balanced"  # supervised, balanced, high

class TaskCreate(TaskBase):
    pass

class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    complexity: Optional[float] = None
    status: Optional[str] = None
    autonomy_mode: Optional[str] = None

class TaskResponse(TaskBase):
    id: str
    user_id: str
    status: str
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)
