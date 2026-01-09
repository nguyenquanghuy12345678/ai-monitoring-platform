"""
Security Monitoring Use Case
Detect security anomalies and threats
"""

import pandas as pd
from typing import Dict, Any, Optional
from loguru import logger

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from core_ai.anomaly import IsolationForestDetector, LSTMAutoencoder
from core_ai.preprocessing import DataPreprocessor, FeatureEngineer


class SecurityMonitor:
    """
    Security Monitoring
    
    Detects:
    - Unusual login attempts
    - Suspicious network connections
    - Abnormal access patterns
    - DDoS indicators
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        if config is None:
            config = {}
        
        self.alert_priority = config.get('alert_priority', 'high')
        
        self.preprocessor = DataPreprocessor(config.get('preprocessing', {}))
        self.feature_engineer = FeatureEngineer(config.get('features', {}))
        
        # Use high sensitivity for security
        self.anomaly_detector = IsolationForestDetector({'contamination': 0.05})
        
        logger.info(f"Initialized Security Monitor (priority: {self.alert_priority})")
    
    def analyze(self, df: pd.DataFrame, security_metric: str = 'login_attempts') -> Dict[str, Any]:
        """Analyze security metrics"""
        logger.info(f"Analyzing security metric: {security_metric}")
        
        df_clean = self.preprocessor.preprocess(df)
        df_features = self.feature_engineer.engineer_features(df_clean)
        
        feature_cols = [col for col in df_features.columns 
                       if col not in ['timestamp', 'metric_name', 'source']]
        X = df_features[feature_cols].values
        
        anomaly_result = self.anomaly_detector.detect_anomalies(X)
        
        # Classify threat level
        threat_level = self._classify_threat_level(anomaly_result['anomaly_percentage'])
        
        result = {
            'use_case': 'security',
            'metric': security_metric,
            'threat_level': threat_level,
            'anomalies': {
                'count': anomaly_result['anomaly_count'],
                'percentage': anomaly_result['anomaly_percentage'],
                'indices': anomaly_result['anomaly_indices']
            },
            'recommendations': self._generate_recommendations(threat_level)
        }
        
        logger.info(f"Security analysis complete. Threat level: {threat_level}")
        return result
    
    def _classify_threat_level(self, anomaly_percentage: float) -> str:
        """Classify threat level based on anomaly percentage"""
        if anomaly_percentage < 2:
            return 'low'
        elif anomaly_percentage < 5:
            return 'medium'
        elif anomaly_percentage < 10:
            return 'high'
        else:
            return 'critical'
    
    def _generate_recommendations(self, threat_level: str) -> list:
        """Generate security recommendations"""
        recommendations = {
            'low': ['Continue monitoring', 'Review logs periodically'],
            'medium': ['Investigate anomalies', 'Check access logs', 'Verify user activities'],
            'high': ['Immediate investigation required', 'Check for unauthorized access', 
                    'Review firewall rules', 'Contact security team'],
            'critical': ['URGENT: Potential security breach', 'Isolate affected systems',
                        'Activate incident response', 'Alert security operations center']
        }
        return recommendations.get(threat_level, [])
