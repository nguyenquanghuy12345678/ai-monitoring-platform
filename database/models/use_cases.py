"""Use case models"""

from sqlalchemy import Column, String, Boolean, Float, Integer, DateTime, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
import uuid
from .base import BaseModel


class UseCase(BaseModel):
    """Use case configurations"""
    __tablename__ = 'use_cases'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    use_case_name = Column(String(200), nullable=False)
    use_case_type = Column(String(50), nullable=False, index=True)  # network_traffic, app_performance, security
    description = Column(Text)
    configuration = Column(JSONB, nullable=False)
    is_active = Column(Boolean, default=True)
    created_by = Column(UUID(as_uuid=True), ForeignKey('users.id'))
    
    # Relationships
    metrics = relationship("UseCaseMetric", back_populates="use_case", cascade="all, delete-orphan")
    analysis_results = relationship("UseCaseAnalysisResult", back_populates="use_case", cascade="all, delete-orphan")
    alert_rules = relationship("AlertRule", back_populates="use_case", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<UseCase(name='{self.use_case_name}', type='{self.use_case_type}')>"


class UseCaseMetric(BaseModel):
    """Metrics associated with use cases"""
    __tablename__ = 'use_case_metrics'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    use_case_id = Column(UUID(as_uuid=True), ForeignKey('use_cases.id', ondelete='CASCADE'), nullable=False)
    metric_id = Column(UUID(as_uuid=True), ForeignKey('metrics_catalog.id', ondelete='CASCADE'), nullable=False)
    weight = Column(Float, default=1.0)
    is_primary = Column(Boolean, default=False)
    created_at = Column(DateTime, default=None)
    
    # Relationships
    use_case = relationship("UseCase", back_populates="metrics")
    metric = relationship("MetricsCatalog", back_populates="use_case_metrics")
    
    def __repr__(self):
        return f"<UseCaseMetric(use_case_id='{self.use_case_id}', metric_id='{self.metric_id}')>"


class UseCaseAnalysisResult(BaseModel):
    """Results from use case analysis"""
    __tablename__ = 'use_case_analysis_results'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    use_case_id = Column(UUID(as_uuid=True), ForeignKey('use_cases.id', ondelete='CASCADE'), nullable=False)
    analysis_timestamp = Column(DateTime, nullable=False, index=True)
    anomaly_count = Column(Integer, default=0)
    anomaly_percentage = Column(Float)
    predictions = Column(JSONB)
    summary_statistics = Column(JSONB)
    recommendations = Column(JSONB)
    created_at = Column(DateTime, default=None)
    
    # Relationships
    use_case = relationship("UseCase", back_populates="analysis_results")
    
    def __repr__(self):
        return f"<UseCaseAnalysisResult(use_case_id='{self.use_case_id}', timestamp='{self.analysis_timestamp}')>"
