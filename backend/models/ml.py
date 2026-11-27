import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Text, Float, Integer, Index
from sqlalchemy.orm import relationship
from backend.core.database import Base
from backend.models.user import gen_uuid, utc_now

class MLDataset(Base):
    __tablename__ = "ml_datasets"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    name = Column(String(255), nullable=False)
    version = Column(String(50), nullable=False)
    record_count = Column(Integer, default=0, nullable=False)
    features_schema_json = Column(Text, nullable=False)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    training_runs = relationship("MLTrainingRun", back_populates="dataset")

class MLModelRecord(Base):
    __tablename__ = "ml_models"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    model_name = Column(String(255), nullable=False)
    model_type = Column(String(100), nullable=False)  # logistic_regression, random_forest, gradient_boosting
    version = Column(String(50), nullable=False)
    file_path = Column(String(500), nullable=False)
    hyperparameters_json = Column(Text, nullable=False)
    metrics_json = Column(Text, nullable=False)  # accuracy, precision, recall, f1, macro_f1, weighted_f1, roc_auc, latency_ms
    is_active = Column(Boolean, default=False, nullable=False)
    trained_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    training_runs = relationship("MLTrainingRun", back_populates="model")
    predictions = relationship("MLPrediction", back_populates="model")

class MLTrainingRun(Base):
    __tablename__ = "ml_training_runs"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    model_id = Column(String(36), ForeignKey("ml_models.id", ondelete="CASCADE"), nullable=False, index=True)
    dataset_id = Column(String(36), ForeignKey("ml_datasets.id", ondelete="CASCADE"), nullable=False, index=True)
    status = Column(String(50), default="completed", nullable=False)
    duration_sec = Column(Float, default=0.0, nullable=False)
    metrics_summary_json = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    model = relationship("MLModelRecord", back_populates="training_runs")
    dataset = relationship("MLDataset", back_populates="training_runs")

class MLPrediction(Base):
    __tablename__ = "ml_predictions"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    task_id = Column(String(36), ForeignKey("tasks.id", ondelete="SET NULL"), nullable=True, index=True)
    model_id = Column(String(36), ForeignKey("ml_models.id", ondelete="CASCADE"), nullable=False, index=True)
    input_features_json = Column(Text, nullable=False)
    predicted_autonomy_mode = Column(String(50), nullable=False)
    confidence = Column(Float, default=0.0, nullable=False)
    applied_mode = Column(String(50), nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    model = relationship("MLModelRecord", back_populates="predictions")
