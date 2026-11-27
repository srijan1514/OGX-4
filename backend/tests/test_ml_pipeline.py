import pytest
from fastapi.testclient import TestClient
from backend.main import app
from backend.ml.dataset import generate_synthetic_telemetry_dataset
from backend.ml.pipeline import train_and_evaluate_models
from backend.ml.registry import ml_registry

client = TestClient(app)

def test_synthetic_dataset_generation():
    df = generate_synthetic_telemetry_dataset(num_samples=100, random_seed=42)
    assert len(df) == 100
    assert "task_complexity" in df.columns
    assert "override_count" in df.columns
    assert "target_code" in df.columns
    assert set(df["target"].unique()).issubset({"supervised", "balanced", "high"})

def test_ml_pipeline_training_and_metrics():
    res = train_and_evaluate_models()
    assert res["status"] == "success"
    assert res["best_model_name"] in ["logistic_regression", "random_forest", "gradient_boosting"]
    assert len(res["models_comparison"]) == 3

    # Check each candidate model has all required metrics
    for m in res["models_comparison"]:
        assert 0.0 <= m["accuracy"] <= 1.0
        assert 0.0 <= m["weighted_f1"] <= 1.0
        assert 0.0 <= m["macro_f1"] <= 1.0
        assert "confusion_matrix" in m
        assert m["training_duration_sec"] >= 0.0
        assert m["inference_latency_ms"] >= 0.0

def test_ml_inference_and_safety_policy():
    # Test high complexity & high overrides -> should recommend supervised
    pred1 = ml_registry.predict_autonomy_recommendation(
        task_complexity=2.8,
        task_category="Architecture",
        historic_approvals=1,
        historic_rejections=4,
        historic_overrides=5,
        historic_failures=1,
    )
    assert pred1["recommended_mode"] in ["supervised", "balanced"]
    assert pred1["confidence"] > 0.3

    # Test safety policy: if raw prediction was 'high' but overrides >= 2, must be capped to balanced
    pred2 = ml_registry.predict_autonomy_recommendation(
        task_complexity=1.2,
        task_category="Engineering",
        historic_approvals=8,
        historic_rejections=0,
        historic_overrides=3,  # >= 2 triggers safety policy
        historic_failures=0,
    )
    assert pred2["recommended_mode"] != "high"  # Capped by safety policy
