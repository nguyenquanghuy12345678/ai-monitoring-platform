"""Dashboard models"""

from sqlalchemy import Column, String, Boolean, Integer, DateTime, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
import uuid
from .base import BaseModel


class Dashboard(BaseModel):
    """Dashboard configurations"""
    __tablename__ = 'dashboards'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    dashboard_name = Column(String(200), nullable=False)
    description = Column(Text)
    layout_config = Column(JSONB)
    is_public = Column(Boolean, default=False)
    is_default = Column(Boolean, default=False)
    owner_id = Column(UUID(as_uuid=True), ForeignKey('users.id'))
    
    # Relationships
    owner = relationship("User", back_populates="owned_dashboards")
    widgets = relationship("DashboardWidget", back_populates="dashboard", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Dashboard(name='{self.dashboard_name}', owner_id='{self.owner_id}')>"


class DashboardWidget(BaseModel):
    """Dashboard widget configurations"""
    __tablename__ = 'dashboard_widgets'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    dashboard_id = Column(UUID(as_uuid=True), ForeignKey('dashboards.id', ondelete='CASCADE'), nullable=False)
    widget_type = Column(String(50), nullable=False)  # chart, table, metric, alert_list
    widget_title = Column(String(200))
    widget_config = Column(JSONB, nullable=False)
    position = Column(JSONB)  # x, y, width, height
    refresh_interval_seconds = Column(Integer, default=60)
    
    # Relationships
    dashboard = relationship("Dashboard", back_populates="widgets")
    
    def __repr__(self):
        return f"<DashboardWidget(type='{self.widget_type}', title='{self.widget_title}')>"
