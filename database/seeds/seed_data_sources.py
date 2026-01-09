"""Seed data for data sources"""

from sqlalchemy.orm import Session
from database.models import DataSource, MetricsCatalog, User
import uuid


def seed_data_sources(db: Session):
    """Seed initial data sources"""
    
    # Check if data sources already exist
    if db.query(DataSource).count() > 0:
        return
    
    # Get admin user
    admin = db.query(User).filter_by(username="admin").first()
    
    # Zabbix data source
    zabbix_source = DataSource(
        id=uuid.uuid4(),
        source_name="Zabbix Production",
        source_type="zabbix",
        connection_config={
            "url": "http://zabbix.example.com/api_jsonrpc.php",
            "username": "admin",
            "password": "zabbix",
            "verify_ssl": False
        },
        is_active=True,
        status="active",
        sync_interval_seconds=300,
        created_by=admin.id if admin else None
    )
    
    # Prometheus data source
    prometheus_source = DataSource(
        id=uuid.uuid4(),
        source_name="Prometheus Cluster",
        source_type="prometheus",
        connection_config={
            "url": "http://prometheus.example.com:9090",
            "timeout": 30
        },
        is_active=True,
        status="active",
        sync_interval_seconds=60,
        created_by=admin.id if admin else None
    )
    
    # Application logs data source
    app_logs_source = DataSource(
        id=uuid.uuid4(),
        source_name="Application Logs",
        source_type="app_logs",
        connection_config={
            "log_path": "/var/log/applications",
            "log_pattern": "*.log",
            "parser": "json"
        },
        is_active=True,
        status="active",
        sync_interval_seconds=120,
        created_by=admin.id if admin else None
    )
    
    db.add_all([zabbix_source, prometheus_source, app_logs_source])
    db.flush()
    
    # Add sample metrics
    metrics = [
        # Zabbix metrics
        MetricsCatalog(
            data_source_id=zabbix_source.id,
            metric_key="net.if.in[eth0]",
            metric_name="Network In eth0",
            metric_type="gauge",
            unit="bytes/s",
            description="Incoming network traffic on eth0",
            is_monitored=True
        ),
        MetricsCatalog(
            data_source_id=zabbix_source.id,
            metric_key="net.if.out[eth0]",
            metric_name="Network Out eth0",
            metric_type="gauge",
            unit="bytes/s",
            description="Outgoing network traffic on eth0",
            is_monitored=True
        ),
        MetricsCatalog(
            data_source_id=zabbix_source.id,
            metric_key="system.cpu.load",
            metric_name="CPU Load",
            metric_type="gauge",
            unit="%",
            description="System CPU load",
            is_monitored=True
        ),
        # Prometheus metrics
        MetricsCatalog(
            data_source_id=prometheus_source.id,
            metric_key="node_cpu_seconds_total",
            metric_name="CPU Seconds Total",
            metric_type="counter",
            unit="seconds",
            description="Total CPU time",
            is_monitored=True
        ),
        MetricsCatalog(
            data_source_id=prometheus_source.id,
            metric_key="node_memory_MemAvailable_bytes",
            metric_name="Available Memory",
            metric_type="gauge",
            unit="bytes",
            description="Available system memory",
            is_monitored=True
        )
    ]
    
    db.add_all(metrics)
