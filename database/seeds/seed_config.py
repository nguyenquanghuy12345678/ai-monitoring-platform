"""Seed data for system configuration"""

from sqlalchemy.orm import Session
from database.models import SystemConfig, DataRetentionPolicy, User
import uuid


def seed_system_config(db: Session):
    """Seed system configuration"""
    
    # Check if config already exists
    if db.query(SystemConfig).count() > 0:
        return
    
    # Get admin user
    admin = db.query(User).filter_by(username="admin").first()
    
    configs = [
        SystemConfig(
            config_key="anomaly_detection.threshold",
            config_value={"default": 0.7, "critical": 0.9},
            description="Anomaly detection score thresholds",
            is_sensitive=False,
            updated_by=admin.id if admin else None
        ),
        SystemConfig(
            config_key="prediction.default_horizon",
            config_value={"hours": 24, "points": 288},
            description="Default prediction horizon",
            is_sensitive=False,
            updated_by=admin.id if admin else None
        ),
        SystemConfig(
            config_key="alerts.email",
            config_value={
                "smtp_host": "smtp.gmail.com",
                "smtp_port": 587,
                "from_email": "alerts@ai-monitoring.com"
            },
            description="Email alert configuration",
            is_sensitive=True,
            updated_by=admin.id if admin else None
        ),
        SystemConfig(
            config_key="alerts.slack",
            config_value={
                "webhook_url": "https://hooks.slack.com/services/YOUR/WEBHOOK/URL",
                "channel": "#monitoring-alerts"
            },
            description="Slack integration configuration",
            is_sensitive=True,
            updated_by=admin.id if admin else None
        ),
        SystemConfig(
            config_key="data_processing.batch_size",
            config_value={"default": 1000, "max": 10000},
            description="Data processing batch sizes",
            is_sensitive=False,
            updated_by=admin.id if admin else None
        ),
        SystemConfig(
            config_key="model_training.schedule",
            config_value={
                "enabled": True,
                "cron": "0 2 * * *",  # 2 AM daily
                "auto_retrain_days": 7
            },
            description="Model training schedule",
            is_sensitive=False,
            updated_by=admin.id if admin else None
        )
    ]
    
    db.add_all(configs)
    db.flush()
    
    # Data retention policies
    retention_policies = [
        DataRetentionPolicy(
            table_name="raw_metrics",
            retention_days=90,
            is_active=True
        ),
        DataRetentionPolicy(
            table_name="processed_metrics",
            retention_days=180,
            is_active=True
        ),
        DataRetentionPolicy(
            table_name="detected_anomalies",
            retention_days=365,
            is_active=True
        ),
        DataRetentionPolicy(
            table_name="predictions",
            retention_days=180,
            is_active=True
        ),
        DataRetentionPolicy(
            table_name="alerts",
            retention_days=365,
            is_active=True
        ),
        DataRetentionPolicy(
            table_name="audit_logs",
            retention_days=730,  # 2 years
            is_active=True
        )
    ]
    
    db.add_all(retention_policies)
