"""Audit log model"""

from sqlalchemy import Column, String, DateTime, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID, JSONB
import uuid
from .base import BaseModel


class AuditLog(BaseModel):
    """Audit trail for system actions"""
    __tablename__ = 'audit_logs'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey('users.id'), index=True)
    action = Column(String(100), nullable=False, index=True)  # create, update, delete, login, logout
    entity_type = Column(String(100))  # model, data_source, alert, etc.
    entity_id = Column(UUID(as_uuid=True))
    changes = Column(JSONB)  # Before/after values
    ip_address = Column(String(50))
    user_agent = Column(Text)
    created_at = Column(DateTime, default=None, index=True)
    
    def __repr__(self):
        return f"<AuditLog(user_id='{self.user_id}', action='{self.action}', entity_type='{self.entity_type}')>"
