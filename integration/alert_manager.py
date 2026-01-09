"""
Alert Manager - Send alerts via multiple channels
"""

import smtplib
import requests
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Dict, Any, List
from datetime import datetime
from loguru import logger


class AlertManager:
    """Manage alerts across multiple channels"""
    
    def __init__(self, config: Dict[str, Any]):
        self.enabled = config.get('enabled', True)
        self.channels = config.get('channels', [])
        
        logger.info(f"Initialized Alert Manager with {len(self.channels)} channels")
    
    def send_alert(self, alert: Dict[str, Any]) -> bool:
        """
        Send alert to all configured channels
        
        Args:
            alert: Alert data with:
                - title: Alert title
                - message: Alert message
                - severity: low, medium, high, critical
                - timestamp: Alert timestamp
                - metadata: Additional data
        """
        if not self.enabled:
            logger.debug("Alert Manager disabled")
            return False
        
        alert['timestamp'] = alert.get('timestamp', datetime.now().isoformat())
        
        success = True
        for channel in self.channels:
            if not channel.get('enabled', True):
                continue
            
            channel_type = channel.get('type')
            
            try:
                if channel_type == 'email':
                    self._send_email(alert, channel)
                elif channel_type == 'webhook':
                    self._send_webhook(alert, channel)
                elif channel_type == 'slack':
                    self._send_slack(alert, channel)
                else:
                    logger.warning(f"Unknown channel type: {channel_type}")
                    success = False
            
            except Exception as e:
                logger.error(f"Failed to send alert via {channel_type}: {e}")
                success = False
        
        return success
    
    def _send_email(self, alert: Dict[str, Any], channel: Dict[str, Any]) -> None:
        """Send email alert"""
        msg = MIMEMultipart()
        msg['From'] = channel['from_email']
        msg['To'] = ', '.join(channel['to_emails'])
        msg['Subject'] = f"[{alert['severity'].upper()}] {alert['title']}"
        
        body = f"""
Alert: {alert['title']}
Severity: {alert['severity']}
Time: {alert['timestamp']}

{alert['message']}

---
AI Monitoring Platform
        """
        
        msg.attach(MIMEText(body, 'plain'))
        
        with smtplib.SMTP(channel['smtp_server'], channel['smtp_port']) as server:
            server.starttls()
            server.login(channel['from_email'], channel.get('password', ''))
            server.send_message(msg)
        
        logger.info(f"Email alert sent to {channel['to_emails']}")
    
    def _send_webhook(self, alert: Dict[str, Any], channel: Dict[str, Any]) -> None:
        """Send webhook alert"""
        response = requests.post(
            channel['url'],
            json=alert,
            headers=channel.get('headers', {}),
            timeout=10
        )
        response.raise_for_status()
        
        logger.info(f"Webhook alert sent to {channel['url']}")
    
    def _send_slack(self, alert: Dict[str, Any], channel: Dict[str, Any]) -> None:
        """Send Slack alert"""
        severity_colors = {
            'low': '#36a64f',
            'medium': '#ff9900',
            'high': '#ff6600',
            'critical': '#ff0000'
        }
        
        payload = {
            'attachments': [{
                'color': severity_colors.get(alert['severity'], '#808080'),
                'title': alert['title'],
                'text': alert['message'],
                'fields': [
                    {'title': 'Severity', 'value': alert['severity'], 'short': True},
                    {'title': 'Time', 'value': alert['timestamp'], 'short': True}
                ],
                'footer': 'AI Monitoring Platform'
            }]
        }
        
        response = requests.post(channel['webhook_url'], json=payload, timeout=10)
        response.raise_for_status()
        
        logger.info("Slack alert sent")
    
    def create_anomaly_alert(self, anomaly_count: int, total: int, details: Dict[str, Any]) -> Dict[str, Any]:
        """Create standardized anomaly alert"""
        percentage = (anomaly_count / total) * 100 if total > 0 else 0
        
        severity = 'low'
        if percentage > 10:
            severity = 'critical'
        elif percentage > 5:
            severity = 'high'
        elif percentage > 2:
            severity = 'medium'
        
        return {
            'title': f'Anomaly Detected: {anomaly_count} anomalies found',
            'message': f'{anomaly_count} anomalies detected out of {total} data points ({percentage:.2f}%)',
            'severity': severity,
            'metadata': details
        }
