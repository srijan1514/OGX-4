import os
import time
import json
from pathlib import Path
from typing import Dict, Any, List, Tuple
import joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix

from backend.ml.dataset import get_training_dataset, FEATURE_NAMES, REVERSE_TARGET_MAP
from backend.core.config import settings

def train_and_evaluate_models() -> Dict[str, Any]:
    """Train baseline Logistic Regression, Random Forest, and Gradient Boosting models.
    
    Calculates: Accuracy, Precision, Recall, Macro F1, Weighted F1, Confusion Matrix, Latency.
    Saves the best model and serializes artifacts.
    """
    df, is_synthetic = get_training_dataset()
    X = df[FEATURE_NAMES].values
    y = df["target_code"].values

    # Train / Test split (80 / 20 with stratified sampling and fixed seed)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42, stratify=y
    )

    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    # Candidate models
    models = {
        "logistic_regression": LogisticRegression(max_iter=500, random_state=42),
        "random_forest": RandomForestClassifier(n_estimators=60, max_depth=6, random_state=42),
        "gradient_boosting": GradientBoostingClassifier(n_estimators=60, max_depth=4, random_state=42),
    }

    results = []
    trained_artifacts = {}

    for name, clf in models.items():
        t0 = time.perf_counter()
        clf.fit(X_train_scaled, y_train)
        training_duration_sec = time.perf_counter() - t0

        # Inference latency benchmarking (100 runs)
        t_inf0 = time.perf_counter()
        for _ in range(100):
            clf.predict(X_test_scaled[:1])
        avg_inference_latency_ms = ((time.perf_counter() - t_inf0) / 100.0) * 1000.0

        y_pred = clf.predict(X_test_scaled)

        acc = float(accuracy_score(y_test, y_pred))
        prec_macro = float(precision_score(y_test, y_pred, average="macro", zero_division=0))
        prec_weighted = float(precision_score(y_test, y_pred, average="weighted", zero_division=0))
        rec_macro = float(recall_score(y_test, y_pred, average="macro", zero_division=0))
        rec_weighted = float(recall_score(y_test, y_pred, average="weighted", zero_division=0))
        f1_macro = float(f1_score(y_test, y_pred, average="macro", zero_division=0))
        f1_weighted = float(f1_score(y_test, y_pred, average="weighted", zero_division=0))
        cm = confusion_matrix(y_test, y_pred).tolist()

        metric_dict = {
            "model_name": name,
            "accuracy": acc,
            "precision_macro": prec_macro,
            "precision_weighted": prec_weighted,
            "recall_macro": rec_macro,
            "recall_weighted": rec_weighted,
            "macro_f1": f1_macro,
            "weighted_f1": f1_weighted,
            "confusion_matrix": cm,
            "training_duration_sec": training_duration_sec,
            "inference_latency_ms": avg_inference_latency_ms,
            "is_baseline": (name == "logistic_regression"),
        }
        results.append(metric_dict)
        trained_artifacts[name] = clf

    # Select best model based on weighted_f1
    best_result = max(results, key=lambda x: x["weighted_f1"])
    best_model_name = best_result["model_name"]
    best_clf = trained_artifacts[best_model_name]

    # Save model artifact
    models_dir = Path(settings.ML_MODELS_DIR)
    models_dir.mkdir(parents=True, exist_ok=True)
    
    version = f"v_{int(time.time())}"
    artifact_path = models_dir / f"autonomy_recommender_{best_model_name}_{version}.joblib"
    scaler_path = models_dir / "feature_scaler.joblib"

    joblib.dump({"model": best_clf, "scaler": scaler, "feature_names": FEATURE_NAMES}, artifact_path)
    joblib.dump(scaler, scaler_path)

    return {
        "status": "success",
        "dataset_mode": "synthetic_demonstration" if is_synthetic else "measured_database",
        "dataset_records": len(df),
        "best_model_name": best_model_name,
        "best_model_version": version,
        "artifact_path": str(artifact_path),
        "models_comparison": results,
    }
