"""
Webhook Handler - Receive webhooks from external systems
"""

from typing import Dict, Any, Optional
from loguru import logger


class WebhookHandler:
    """Handle incoming webhooks"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        logger.info("Initialized Webhook Handler")
    
    def handle_zabbix_webhook(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Process webhook from Zabbix"""
        logger.info(f"Received Zabbix webhook: {payload.get('event', 'unknown')}")
        
        # Extract relevant data
        event_data = {
            'source': 'zabbix',
            'event_id': payload.get('event_id'),
            'trigger_name': payload.get('trigger_name'),
            'severity': payload.get('severity'),
            'timestamp': payload.get('timestamp'),
            'host': payload.get('host'),
            'value': payload.get('value')
        }
        
        return event_data
    
    def handle_prometheus_webhook(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Process webhook from Prometheus Alertmanager"""
        logger.info(f"Received Prometheus webhook")
        
        alerts = payload.get('alerts', [])
        processed_alerts = []
        
        for alert in alerts:
            processed_alerts.append({
                'source': 'prometheus',
                'alert_name': alert.get('labels', {}).get('alertname'),
                'status': alert.get('status'),
                'severity': alert.get('labels', {}).get('severity'),
                'timestamp': alert.get('startsAt'),
                'description': alert.get('annotations', {}).get('description')
            })
        
        return {'alerts': processed_alerts}
    
    def handle_generic_webhook(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Process generic webhook"""
        logger.info("Received generic webhook")
        return {'source': 'generic', 'payload': payload}
