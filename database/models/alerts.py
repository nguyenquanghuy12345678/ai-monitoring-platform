"""Alert and notification models"""

from sqlalchemy import Column, String, Boolean, Integer, DateTime, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
import uuid
from .base import BaseModel


class AlertRule(BaseModel):
    """Alert rules configuration"""
    __tablename__ = 'alert_rules'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    rule_name = Column(String(200), nullable=False)
    rule_type = Column(String(50), nullable=False)  # threshold, anomaly, prediction
    metric_id = Column(UUID(as_uuid=True), ForeignKey('metrics_catalog.id', ondelete='CASCADE'))
    use_case_id = Column(UUID(as_uuid=True), ForeignKey('use_cases.id', ondelete='CASCADE'))
    conditions = Column(JSONB, nullable=False)
    severity = Column(String(50), nullable=False)  # low, medium, high, critical
    is_active = Column(Boolean, default=True)
    notification_channels = Column(JSONB)  # email, slack, webhook
    cooldown_minutes = Column(Integer, default=30)
    created_by = Column(UUID(as_uuid=True), ForeignKey('users.id'))
    
    # Relationships
    metric = relationship("MetricsCatalog", back_populates="alert_rules")
    use_case = relationship("UseCase", back_populates="alert_rules")
    alerts = relationship("Alert", back_populates="rule", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<AlertRule(name='{self.rule_name}', type='{self.rule_type}', severity='{self.severity}')>"


class Alert(BaseModel):
    """Alert instances"""
    __tablename__ = 'alerts'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    alert_rule_id = Column(UUID(as_uuid=True), ForeignKey('alert_rules.id', ondelete='CASCADE'))
    anomaly_id = Column(UUID(as_uuid=True), ForeignKey('detected_anomalies.id'))
    title = Column(String(300), nullable=False)
    message = Column(Text, nullable=False)
    severity = Column(String(50), nullable=False, index=True)
    status = Column(String(50), default='new', index=True)  # new, acknowledged, resolved, silenced
    triggered_at = Column(DateTime, nullable=False, index=True)
    acknowledged_at = Column(DateTime)
    acknowledged_by = Column(UUID(as_uuid=True), ForeignKey('users.id'))
    resolved_at = Column(DateTime)
    resolved_by = Column(UUID(as_uuid=True), ForeignKey('users.id'))
    alert_metadata = Column(JSONB)
    
    # Relationships
    rule = relationship("AlertRule", back_populates="alerts")
    anomaly = relationship("DetectedAnomaly", back_populates="alerts")
    notifications = relationship("AlertNotification", back_populates="alert", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Alert(title='{self.title}', severity='{self.severity}', status='{self.status}')>"


class AlertNotification(BaseModel):
    """Alert notification delivery tracking"""
    __tablename__ = 'alert_notifications'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    alert_id = Column(UUID(as_uuid=True), ForeignKey('alerts.id', ondelete='CASCADE'), nullable=False)
    channel_type = Column(String(50), nullable=False)  # email, slack, webhook, sms
    recipient = Column(String(500), nullable=False)
    status = Column(String(50), default='pending')  # pending, sent, failed, retrying
    sent_at = Column(DateTime)
    error_message = Column(Text)
    retry_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=None)
    
    # Relationships
    alert = relationship("Alert", back_populates="notifications")
    
    def __repr__(self):
        return f"<AlertNotification(alert_id='{self.alert_id}', channel='{self.channel_type}', status='{self.status}')>"
