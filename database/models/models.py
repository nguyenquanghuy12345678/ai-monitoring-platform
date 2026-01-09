"""AI models and training history"""

from sqlalchemy import Column, String, Boolean, Integer, Float, DateTime, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
import uuid
from .base import BaseModel


class AIModel(BaseModel):
    """AI/ML models for anomaly detection and prediction"""
    __tablename__ = 'ai_models'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    model_name = Column(String(200), nullable=False)
    model_type = Column(String(50), nullable=False, index=True)  # isolation_forest, lstm_autoencoder, etc.
    model_category = Column(String(50), nullable=False, index=True)  # anomaly_detection, prediction
    version = Column(String(50), nullable=False)
    model_path = Column(String(500))
    hyperparameters = Column(JSONB)
    training_config = Column(JSONB)
    is_active = Column(Boolean, default=True)
    trained_at = Column(DateTime)
    trained_by = Column(UUID(as_uuid=True), ForeignKey('users.id'))
    
    # Relationships
    trainer = relationship("User", back_populates="trained_models", foreign_keys=[trained_by])
    training_history = relationship("ModelTrainingHistory", back_populates="model", cascade="all, delete-orphan")
    evaluations = relationship("ModelEvaluation", back_populates="model", cascade="all, delete-orphan")
    anomalies = relationship("DetectedAnomaly", back_populates="model")
    predictions = relationship("Prediction", back_populates="model")
    
    def __repr__(self):
        return f"<AIModel(name='{self.model_name}', type='{self.model_type}', version='{self.version}')>"


class ModelTrainingHistory(BaseModel):
    """Training history for AI models"""
    __tablename__ = 'model_training_history'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    model_id = Column(UUID(as_uuid=True), ForeignKey('ai_models.id', ondelete='CASCADE'), nullable=False)
    training_samples = Column(Integer)
    training_duration_seconds = Column(Float)
    training_metrics = Column(JSONB)
    dataset_info = Column(JSONB)
    status = Column(String(50))  # success, failed, in_progress
    error_message = Column(Text)
    started_at = Column(DateTime, nullable=False)
    completed_at = Column(DateTime)
    trained_by = Column(UUID(as_uuid=True), ForeignKey('users.id'))
    
    # Relationships
    model = relationship("AIModel", back_populates="training_history")
    
    def __repr__(self):
        return f"<ModelTrainingHistory(model_id='{self.model_id}', status='{self.status}')>"


class ModelEvaluation(BaseModel):
    """Model evaluation results"""
    __tablename__ = 'model_evaluation'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    model_id = Column(UUID(as_uuid=True), ForeignKey('ai_models.id', ondelete='CASCADE'), nullable=False)
    evaluation_type = Column(String(50))  # anomaly, prediction
    test_samples = Column(Integer)
    metrics = Column(JSONB, nullable=False)  # precision, recall, f1, rmse, mae
    confusion_matrix = Column(JSONB)
    evaluated_at = Column(DateTime, default=None)
    evaluated_by = Column(UUID(as_uuid=True), ForeignKey('users.id'))
    
    # Relationships
    model = relationship("AIModel", back_populates="evaluations")
    
    def __repr__(self):
        return f"<ModelEvaluation(model_id='{self.model_id}', type='{self.evaluation_type}')>"
