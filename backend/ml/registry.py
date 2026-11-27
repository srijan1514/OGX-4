import os
import json
import time
from pathlib import Path
from typing import Dict, Any, Optional
import joblib
import numpy as np

from backend.core.config import settings
from backend.core.database import SessionLocal
from backend.models.ml import MLModelRecord, MLTrainingRun, MLPrediction, MLDataset
from backend.ml.dataset import CATEGORY_MAP, REVERSE_TARGET_MAP, FEATURE_NAMES
from backend.ml.pipeline import train_and_evaluate_models

class MLRegistry:
    def __init__(self):
        self._cached_model = None
        self._cached_scaler = None
        self._model_info = None

    def initialize_registry(self):
        """Train models if none exist and register in database."""
        with SessionLocal() as db:
            active_model = db.query(MLModelRecord).filter(MLModelRecord.is_active == True).first()
            if not active_model:
                print("[MLRegistry] No active ML model registered. Running initial pipeline training...")
                res = train_and_evaluate_models()
                self._save_training_to_db(db, res)
                active_model = db.query(MLModelRecord).filter(MLModelRecord.is_active == True).first()

            if active_model and Path(active_model.file_path).exists():
                try:
                    loaded = joblib.load(active_model.file_path)
                    self._cached_model = loaded["model"]
                    self._cached_scaler = loaded["scaler"]
                    self._model_info = {
                        "id": active_model.id,
                        "name": active_model.model_name,
                        "version": active_model.version,
                        "metrics": json.loads(active_model.metrics_json),
                    }
                    print(f"[MLRegistry] Successfully loaded active ML model: {active_model.model_name} ({active_model.version})")
                except Exception as e:
                    print(f"[MLRegistry] Error loading model artifact: {e}")

    def _save_training_to_db(self, db, res: dict):
        # Register dataset
        ds = MLDataset(
            name="interaction_telemetry_dataset",
            version="1.0.0",
            record_count=res["dataset_records"],
            features_schema_json=json.dumps(FEATURE_NAMES),
            description=f"Autonomy supervision dataset ({res['dataset_mode']})",
        )
        db.add(ds)
        db.commit()
        db.refresh(ds)

        best_model_name = res["best_model_name"]
        for m in res["models_comparison"]:
            is_best = (m["model_name"] == best_model_name)
            model_rec = MLModelRecord(
                model_name=m["model_name"],
                model_type=m["model_name"],
                version=res["best_model_version"],
                file_path=res["artifact_path"] if is_best else "",
                hyperparameters_json=json.dumps({"random_state": 42}),
                metrics_json=json.dumps(m),
                is_active=is_best,
            )
            db.add(model_rec)
            db.commit()
            db.refresh(model_rec)

            run = MLTrainingRun(
                model_id=model_rec.id,
                dataset_id=ds.id,
                status="completed",
                duration_sec=m["training_duration_sec"],
                metrics_summary_json=json.dumps({
                    "accuracy": m["accuracy"],
                    "macro_f1": m["macro_f1"],
                    "weighted_f1": m["weighted_f1"],
                }),
            )
            db.add(run)
            db.commit()

    def predict_autonomy_recommendation(
        self,
        task_complexity: float,
        task_category: str,
        historic_approvals: int,
        historic_rejections: int,
        historic_overrides: int,
        historic_failures: int,
        step_count: int = 5,
        user_id: Optional[str] = None,
        task_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Inference API for supervision recommendation. Applies explicit safety policies."""
        if not self._cached_model or not self._cached_scaler:
            self.initialize_registry()

        cat_code = CATEGORY_MAP.get(task_category, 4)
        interrupt_freq = float(historic_overrides) / max(1.0, float(step_count))
        failure_rate = float(historic_failures) / max(1.0, float(step_count))

        features = np.array([[
            task_complexity,
            cat_code,
            historic_approvals,
            historic_rejections,
            historic_overrides,
            interrupt_freq,
            failure_rate,
            step_count,
        ]])

        scaled = self._cached_scaler.transform(features)
        t0 = time.perf_counter()
        pred_code = int(self._cached_model.predict(scaled)[0])
        pred_proba = self._cached_model.predict_proba(scaled)[0]
        confidence = float(pred_proba[pred_code])
        latency_ms = (time.perf_counter() - t0) * 1000.0

        raw_mode = REVERSE_TARGET_MAP.get(pred_code, "balanced")

        # Explicit Safety Policy: Never automatically increase autonomy to 'high' if overrides >= 2 or failures > 0
        applied_mode = raw_mode
        reasoning = f"Recommended by {self._model_info['name']} (confidence {confidence:.2f})"
        if raw_mode == "high" and (historic_overrides >= 2 or historic_failures > 0):
            applied_mode = "balanced"
            reasoning += " -> Safety Policy Enforced: High autonomy capped to 'balanced' due to prior overrides/failures."

        # Log prediction to DB
        with SessionLocal() as db:
            if self._model_info:
                pred_rec = MLPrediction(
                    user_id=user_id,
                    task_id=task_id,
                    model_id=self._model_info["id"],
                    input_features_json=json.dumps(dict(zip(FEATURE_NAMES, features[0].tolist()))),
                    predicted_autonomy_mode=raw_mode,
                    confidence=confidence,
                    applied_mode=applied_mode,
                )
                db.add(pred_rec)
                db.commit()

        return {
            "recommended_mode": applied_mode,
            "raw_predicted_mode": raw_mode,
            "confidence": confidence,
            "inference_latency_ms": latency_ms,
            "model_name": self._model_info["name"] if self._model_info else "unknown",
            "model_version": self._model_info["version"] if self._model_info else "1.0",
            "reasoning": reasoning,
        }

ml_registry = MLRegistry()
