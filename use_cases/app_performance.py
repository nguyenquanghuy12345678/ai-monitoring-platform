"""
Application Performance Monitoring Use Case
Monitor response times, error rates, throughput
"""

import pandas as pd
from typing import Dict, Any, Optional
from loguru import logger

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from core_ai.anomaly import IsolationForestDetector
from core_ai.prediction import ProphetPredictor
from core_ai.preprocessing import DataPreprocessor, FeatureEngineer


class AppPerformanceMonitor:
    """
    Application Performance Monitoring
    
    Tracks:
    - Response time
    - Request rate
    - Error rate
    - Resource usage (CPU, memory)
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        if config is None:
            config = {}
        
        self.sla_thresholds = config.get('sla_threshold', {
            'response_time_ms': 500,
            'error_rate_percent': 1.0
        })
        
        self.preprocessor = DataPreprocessor(config.get('preprocessing', {}))
        self.feature_engineer = FeatureEngineer(config.get('features', {}))
        self.anomaly_detector = IsolationForestDetector({'contamination': 0.03})
        self.predictor = ProphetPredictor(config.get('prediction', {}))
        
        logger.info("Initialized Application Performance Monitor")
    
    def analyze(self, df: pd.DataFrame, metric_type: str = 'response_time') -> Dict[str, Any]:
        """Analyze application performance metrics"""
        logger.info(f"Analyzing {metric_type} for application performance")
        
        df_clean = self.preprocessor.preprocess(df)
        df_features = self.feature_engineer.engineer_features(df_clean)
        
        feature_cols = [col for col in df_features.columns 
                       if col not in ['timestamp', 'metric_name', 'source']]
        X = df_features[feature_cols].values
        
        anomaly_result = self.anomaly_detector.detect_anomalies(X)
        
        # Check SLA violations
        sla_violations = self._check_sla_violations(df_clean, metric_type)
        
        result = {
            'use_case': 'app_performance',
            'metric_type': metric_type,
            'anomalies': {
                'count': anomaly_result['anomaly_count'],
                'percentage': anomaly_result['anomaly_percentage']
            },
            'sla_violations': sla_violations,
            'summary': {
                'mean': float(df_clean['value'].mean()),
                'p50': float(df_clean['value'].quantile(0.5)),
                'p95': float(df_clean['value'].quantile(0.95)),
                'p99': float(df_clean['value'].quantile(0.99))
            }
        }
        
        return result
    
    def _check_sla_violations(self, df: pd.DataFrame, metric_type: str) -> Dict[str, Any]:
        """Check for SLA threshold violations"""
        if metric_type == 'response_time':
            threshold = self.sla_thresholds.get('response_time_ms', 500)
            violations = df[df['value'] > threshold]
        elif metric_type == 'error_rate':
            threshold = self.sla_thresholds.get('error_rate_percent', 1.0)
            violations = df[df['value'] > threshold]
        else:
            return {'count': 0, 'percentage': 0}
        
        return {
            'count': len(violations),
            'percentage': (len(violations) / len(df)) * 100 if len(df) > 0 else 0,
            'threshold': threshold
        }
