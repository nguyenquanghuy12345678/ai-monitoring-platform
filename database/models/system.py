"""System configuration models"""

from sqlalchemy import Column, String, Boolean, Integer, DateTime, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID, JSONB
import uuid
from .base import BaseModel


class SystemConfig(BaseModel):
    """System configuration key-value store"""
    __tablename__ = 'system_config'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    config_key = Column(String(200), unique=True, nullable=False, index=True)
    config_value = Column(JSONB, nullable=False)
    description = Column(Text)
    is_sensitive = Column(Boolean, default=False)
    updated_by = Column(UUID(as_uuid=True), ForeignKey('users.id'))
    updated_at = Column(DateTime, default=None)
    
    def __repr__(self):
        return f"<SystemConfig(key='{self.config_key}')>"


class DataRetentionPolicy(BaseModel):
    """Data retention policies for cleanup"""
    __tablename__ = 'data_retention_policies'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    table_name = Column(String(100), nullable=False)
    retention_days = Column(Integer, nullable=False)
    is_active = Column(Boolean, default=True)
    last_cleanup = Column(DateTime)
    created_at = Column(DateTime, default=None)
    
    def __repr__(self):
        return f"<DataRetentionPolicy(table='{self.table_name}', retention_days={self.retention_days})>"
