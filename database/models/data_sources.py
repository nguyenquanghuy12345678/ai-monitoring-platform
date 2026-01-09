"""Data source models"""

from sqlalchemy import Column, String, Boolean, Integer, DateTime, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
import uuid
from .base import BaseModel


class DataSource(BaseModel):
    """Data source configuration (Zabbix, Prometheus, etc.)"""
    __tablename__ = 'data_sources'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    source_name = Column(String(100), nullable=False)
    source_type = Column(String(50), nullable=False, index=True)  # zabbix, prometheus, app_logs, etc.
    connection_config = Column(JSONB, nullable=False)
    is_active = Column(Boolean, default=True)
    status = Column(String(50), default='active')  # active, inactive, error, maintenance
    last_sync = Column(DateTime)
    sync_interval_seconds = Column(Integer, default=300)
    created_by = Column(UUID(as_uuid=True), ForeignKey('users.id'))
    
    # Relationships
    creator = relationship("User", back_populates="created_data_sources", foreign_keys=[created_by])
    metrics = relationship("MetricsCatalog", back_populates="data_source", cascade="all, delete-orphan")
    raw_metrics = relationship("RawMetric", back_populates="data_source", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<DataSource(name='{self.source_name}', type='{self.source_type}', status='{self.status}')>"


class MetricsCatalog(BaseModel):
    """Catalog of available metrics from data sources"""
    __tablename__ = 'metrics_catalog'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    data_source_id = Column(UUID(as_uuid=True), ForeignKey('data_sources.id', ondelete='CASCADE'), nullable=False)
    metric_key = Column(String(255), nullable=False)
    metric_name = Column(String(255), nullable=False, index=True)
    metric_type = Column(String(50))  # gauge, counter, histogram
    unit = Column(String(50))
    description = Column(Text)
    is_monitored = Column(Boolean, default=False)
    metric_metadata = Column(JSONB)
    created_at = Column(DateTime, default=None)
    
    # Relationships
    data_source = relationship("DataSource", back_populates="metrics")
    raw_metrics = relationship("RawMetric", back_populates="metric", cascade="all, delete-orphan")
    processed_metrics = relationship("ProcessedMetric", back_populates="metric", cascade="all, delete-orphan")
    anomalies = relationship("DetectedAnomaly", back_populates="metric", cascade="all, delete-orphan")
    predictions = relationship("Prediction", back_populates="metric", cascade="all, delete-orphan")
    use_case_metrics = relationship("UseCaseMetric", back_populates="metric", cascade="all, delete-orphan")
    alert_rules = relationship("AlertRule", back_populates="metric", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<MetricsCatalog(name='{self.metric_name}', key='{self.metric_key}')>"
