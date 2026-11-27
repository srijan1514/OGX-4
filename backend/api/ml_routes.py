import json
from typing import List, Dict, Any, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.core.database import get_db
from backend.models.ml import MLModelRecord, MLTrainingRun, MLPrediction
from backend.models.user import User
from backend.api.deps import get_optional_current_user
from backend.schemas.ml import PredictAutonomyRequest, PredictAutonomyResponse, MLTrainingRequest, MLTrainingResponse
from backend.ml.registry import ml_registry
from backend.ml.pipeline import train_and_evaluate_models

router = APIRouter(prefix="/ml", tags=["Machine Learning"])

@router.post("/predict", response_model=PredictAutonomyResponse)
def predict_autonomy(req: PredictAutonomyRequest, user: Optional[User] = Depends(get_optional_current_user)):
    user_id = user.id if user else None
    res = ml_registry.predict_autonomy_recommendation(
        task_complexity=req.task_complexity,
        task_category=req.task_category,
        historic_approvals=req.historic_approvals,
        historic_rejections=req.historic_rejections,
        historic_overrides=req.historic_overrides,
        historic_failures=req.historic_failures,
        step_count=req.step_count,
        user_id=user_id,
    )
    return PredictAutonomyResponse(
        recommended_mode=res["recommended_mode"],
        confidence=res["confidence"],
        model_name=res["model_name"],
        model_version=res["model_version"],
        reasoning=res["reasoning"],
    )

@router.get("/models")
def list_models(db: Session = Depends(get_db)):
    models = db.query(MLModelRecord).order_by(MLModelRecord.trained_at.desc()).all()
    out = []
    for m in models:
        metrics = json.loads(m.metrics_json) if m.metrics_json else {}
        out.append({
            "id": m.id,
            "model_name": m.model_name,
            "model_type": m.model_type,
            "version": m.version,
            "is_active": m.is_active,
            "trained_at": m.trained_at.isoformat(),
            "metrics": metrics,
        })
    return out

@router.post("/train", response_model=MLTrainingResponse)
def train_pipeline(req: MLTrainingRequest, db: Session = Depends(get_db)):
    res = train_and_evaluate_models()
    ml_registry._save_training_to_db(db, res)
    ml_registry.initialize_registry()

    return MLTrainingResponse(
        status="completed",
        best_model_name=res["best_model_name"],
        best_model_version=res["best_model_version"],
        comparison=res["models_comparison"],
        dataset_records=res["dataset_records"],
    )
