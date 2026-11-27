from datetime import datetime
from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field

class PredictAutonomyRequest(BaseModel):
    task_complexity: float = Field(1.5, ge=1.0, le=3.0)
    task_category: str = "Architecture"
    historic_approvals: int = 5
    historic_rejections: int = 1
    historic_overrides: int = 2
    historic_failures: int = 0
    step_count: int = 5

class PredictAutonomyResponse(BaseModel):
    recommended_mode: str  # supervised, balanced, high
    confidence: float
    model_name: str
    model_version: str
    feature_importances: Optional[Dict[str, float]] = None
    reasoning: str

class MLTrainingRequest(BaseModel):
    dataset_name: Optional[str] = "vyrox_interaction_telemetry"
    model_types: Optional[List[str]] = ["logistic_regression", "random_forest", "gradient_boosting"]

class MLTrainingResponse(BaseModel):
    status: str
    best_model_name: str
    best_model_version: str
    comparison: List[Dict[str, Any]]
    dataset_records: int
