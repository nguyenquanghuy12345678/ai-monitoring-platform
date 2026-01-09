"""
Zabbix Sender - Send AI results back to Zabbix
"""

import subprocess
import json
from typing import Dict, Any, Optional
from loguru import logger


class ZabbixSender:
    """Send metrics and alerts back to Zabbix"""
    
    def __init__(self, config: Dict[str, Any]):
        self.server = config.get('server', 'localhost')
        self.port = config.get('port', 10051)
        self.hostname = config.get('hostname', 'AI-Monitor')
        self.items = config.get('items', {})
        self.enabled = config.get('enabled', True)
        
        logger.info(f"Initialized Zabbix Sender (server: {self.server})")
    
    def send(self, key: str, value: Any) -> bool:
        """
        Send single metric to Zabbix
        
        Args:
            key: Zabbix item key
            value: Metric value
        
        Returns:
            bool: Success status
        """
        if not self.enabled:
            logger.debug("Zabbix Sender disabled")
            return False
        
        try:
            cmd = [
                'zabbix_sender',
                '-z', self.server,
                '-p', str(self.port),
                '-s', self.hostname,
                '-k', key,
                '-o', str(value)
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                logger.info(f"Sent to Zabbix: {key}={value}")
                return True
            else:
                logger.error(f"Zabbix sender failed: {result.stderr}")
                return False
        
        except Exception as e:
            logger.error(f"Error sending to Zabbix: {e}")
            return False
    
    def send_anomaly_score(self, score: float) -> bool:
        """Send anomaly score to Zabbix"""
        key = self.items.get('anomaly_score', 'ai.anomaly.score')
        return self.send(key, score)
    
    def send_anomaly_detected(self, detected: bool) -> bool:
        """Send anomaly detection flag"""
        key = self.items.get('anomaly_detected', 'ai.anomaly.detected')
        return self.send(key, 1 if detected else 0)
    
    def send_prediction(self, prediction: float) -> bool:
        """Send prediction value"""
        key = self.items.get('prediction', 'ai.prediction.value')
        return self.send(key, prediction)
    
    def send_batch(self, metrics: Dict[str, Any]) -> bool:
        """Send multiple metrics at once"""
        success = True
        for key, value in metrics.items():
            if not self.send(key, value):
                success = False
        return success
