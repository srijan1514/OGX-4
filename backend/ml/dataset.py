import os
import json
import numpy as np
import pandas as pd
from pathlib import Path
from typing import Tuple, List, Dict, Any
from sqlalchemy.orm import Session
from backend.core.database import SessionLocal
from backend.models.interaction import HumanInteraction, Approval, ExecutionEvent
from backend.models.task import Task
from backend.models.evaluation import EvaluationRecord

CATEGORY_MAP = {
    "Architecture": 0,
    "Incident Postmortem": 1,
    "Rollout": 2,
    "Engineering": 3,
    "General": 4,
}

TARGET_MAP = {
    "supervised": 0,
    "balanced": 1,
    "high": 2,
}

REVERSE_TARGET_MAP = {v: k for k, v in TARGET_MAP.items()}

FEATURE_NAMES = [
    "task_complexity",
    "category_code",
    "approval_count",
    "rejection_count",
    "override_count",
    "interrupt_freq",
    "failure_rate",
    "step_count",
]

def generate_synthetic_telemetry_dataset(num_samples: int = 300, random_seed: int = 42) -> pd.DataFrame:
    """Generate clearly labelled synthetic dataset with documented provenance for ML pipeline testing."""
    np.random.seed(random_seed)
    data = []

    for i in range(num_samples):
        cat_idx = np.random.choice([0, 1, 2, 3, 4], p=[0.25, 0.25, 0.2, 0.2, 0.1])
        complexity = float(np.round(np.random.uniform(1.0, 3.0), 2))
        step_count = int(np.random.choice([4, 5, 6, 7]))
        
        # High complexity & frequent rejections/overrides -> Supervised
        if complexity > 2.2 or np.random.rand() < 0.25:
            rejections = int(np.random.poisson(2.5))
            overrides = int(np.random.poisson(3.0)) + 1
            approvals = int(np.random.poisson(1.5))
            interrupt_freq = float(np.round(overrides / step_count, 3))
            failure_rate = float(np.round(np.random.uniform(0.1, 0.4), 3))
            target = "supervised"
        elif complexity < 1.6 and np.random.rand() < 0.5:
            # Low complexity & high approvals -> High Autonomy
            rejections = 0
            overrides = int(np.random.choice([0, 1]))
            approvals = int(np.random.poisson(4.0)) + 2
            interrupt_freq = float(np.round(overrides / step_count, 3))
            failure_rate = 0.0
            target = "high"
        else:
            # Moderate conditions -> Balanced
            rejections = int(np.random.choice([0, 1]))
            overrides = int(np.random.choice([1, 2]))
            approvals = int(np.random.poisson(3.0))
            interrupt_freq = float(np.round(overrides / step_count, 3))
            failure_rate = float(np.round(np.random.uniform(0.0, 0.15), 3))
            target = "balanced"

        data.append({
            "task_complexity": complexity,
            "category_code": cat_idx,
            "approval_count": approvals,
            "rejection_count": rejections,
            "override_count": overrides,
            "interrupt_freq": interrupt_freq,
            "failure_rate": failure_rate,
            "step_count": step_count,
            "target": target,
            "target_code": TARGET_MAP[target],
        })

    df = pd.DataFrame(data)
    return df

def get_training_dataset() -> Tuple[pd.DataFrame, bool]:
    """Retrieve dataset for model training. Returns (df, is_synthetic)."""
    # Check if sufficient real database evaluation observations exist (>= 50)
    with SessionLocal() as db:
        real_count = db.query(EvaluationRecord).count()
        if real_count >= 50:
            records = db.query(EvaluationRecord).all()
            data = []
            for r in records:
                task = db.query(Task).filter(Task.id == r.task_id).first()
                cat_code = CATEGORY_MAP.get(task.category if task else "General", 4)
                complexity = task.complexity if task else 1.5
                target = "supervised" if r.intervention_count >= 3 else ("high" if r.intervention_count == 0 else "balanced")
                data.append({
                    "task_complexity": complexity,
                    "category_code": cat_code,
                    "approval_count": r.approval_count,
                    "rejection_count": r.rejection_count,
                    "override_count": r.intervention_count,
                    "interrupt_freq": r.intervention_count / 5.0,
                    "failure_rate": 0.0 if r.success else 0.5,
                    "step_count": 5,
                    "target": target,
                    "target_code": TARGET_MAP[target],
                })
            return pd.DataFrame(data), False

    # Otherwise return clearly labeled synthetic demonstration dataset
    return generate_synthetic_telemetry_dataset(num_samples=360, random_seed=42), True
