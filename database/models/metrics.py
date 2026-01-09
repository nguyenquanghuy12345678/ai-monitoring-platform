"""Metrics data models"""

from sqlalchemy import Column, Integer, BigInteger, Float, DateTime, ForeignKey, Boolean
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from .base import BaseModel


class RawMetric(BaseModel):
    """Raw time-series metrics data"""
    __tablename__ = 'raw_metrics'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    data_source_id = Column(UUID(as_uuid=True), ForeignKey('data_sources.id', ondelete='CASCADE'), nullable=False, index=True)
    metric_id = Column(UUID(as_uuid=True), ForeignKey('metrics_catalog.id', ondelete='CASCADE'), nullable=False, index=True)
    timestamp = Column(DateTime, nullable=False, index=True)
    value = Column(Float, nullable=False)
    tags = Column(JSONB)
    created_at = Column(DateTime, default=None)
    
    # Relationships
    data_source = relationship("DataSource", back_populates="raw_metrics")
    metric = relationship("MetricsCatalog", back_populates="raw_metrics")
    
    def __repr__(self):
        return f"<RawMetric(metric_id='{self.metric_id}', timestamp='{self.timestamp}', value={self.value})>"


class ProcessedMetric(BaseModel):
    """Processed metrics with engineered features"""
    __tablename__ = 'processed_metrics'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    metric_id = Column(UUID(as_uuid=True), ForeignKey('metrics_catalog.id', ondelete='CASCADE'), nullable=False, index=True)
    timestamp = Column(DateTime, nullable=False, index=True)
    value = Column(Float, nullable=False)
    
    # Rolling statistics
    rolling_mean_5 = Column(Float)
    rolling_std_5 = Column(Float)
    rolling_mean_10 = Column(Float)
    rolling_std_10 = Column(Float)
    rolling_mean_30 = Column(Float)
    rolling_std_30 = Column(Float)
    
    # Temporal features
    hour_of_day = Column(Integer)
    day_of_week = Column(Integer)
    is_weekend = Column(Boolean)
    
    # Lag features
    lag_1 = Column(Float)
    lag_2 = Column(Float)
    lag_3 = Column(Float)
    
    created_at = Column(DateTime, default=None)
    
    # Relationships
    metric = relationship("MetricsCatalog", back_populates="processed_metrics")
    
    def __repr__(self):
        return f"<ProcessedMetric(metric_id='{self.metric_id}', timestamp='{self.timestamp}')>"
