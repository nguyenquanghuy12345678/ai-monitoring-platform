"""Anomaly detection models"""

from sqlalchemy import Column, Float, DateTime, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
import uuid
from .base import BaseModel


class DetectedAnomaly(BaseModel):
    """Detected anomalies from AI models"""
    __tablename__ = 'detected_anomalies'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    metric_id = Column(UUID(as_uuid=True), ForeignKey('metrics_catalog.id', ondelete='CASCADE'), nullable=False, index=True)
    model_id = Column(UUID(as_uuid=True), ForeignKey('ai_models.id', ondelete='CASCADE'), nullable=False)
    timestamp = Column(DateTime, nullable=False, index=True)
    value = Column(Float, nullable=False)
    anomaly_score = Column(Float, nullable=False)
    severity = Column(String(50), index=True)  # low, medium, high, critical
    confidence = Column(Float)
    context = Column(JSONB)  # Surrounding data points
    status = Column(String(50), default='new', index=True)  # new, investigating, resolved, false_positive
    assigned_to = Column(UUID(as_uuid=True), ForeignKey('users.id'))
    resolution_notes = Column(Text)
    detected_at = Column(DateTime, default=None)
    resolved_at = Column(DateTime)
    
    # Relationships
    metric = relationship("MetricsCatalog", back_populates="anomalies")
    model = relationship("AIModel", back_populates="anomalies")
    assignee = relationship("User", back_populates="assigned_anomalies", foreign_keys=[assigned_to])
    alerts = relationship("Alert", back_populates="anomaly")
    
    def __repr__(self):
        return f"<DetectedAnomaly(metric_id='{self.metric_id}', timestamp='{self.timestamp}', severity='{self.severity}')>"
