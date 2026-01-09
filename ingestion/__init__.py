"""
Data Ingestion Layer
Provides unified interface for collecting data from multiple sources
"""

from .adapters.base_adapter import BaseAdapter
from .adapters.zabbix_adapter import ZabbixAdapter
from .adapters.prometheus_adapter import PrometheusAdapter
from .adapters.app_log_adapter import AppLogAdapter

__all__ = [
    'BaseAdapter',
    'ZabbixAdapter',
    'PrometheusAdapter',
    'AppLogAdapter',
]
