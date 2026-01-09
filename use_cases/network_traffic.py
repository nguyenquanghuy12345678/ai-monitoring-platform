"""
Network Traffic Monitoring Use Case
Detect anomalies and predict bandwidth usage
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, Optional
from loguru import logger

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from core_ai.anomaly import IsolationForestDetector
from core_ai.prediction import ProphetPredictor, LSTMPredictor
from core_ai.preprocessing import DataPreprocessor, FeatureEngineer


class NetworkTrafficMonitor:
    """
    Network Traffic Monitoring Use Case
    
    Monitors:
    - Bandwidth in/out
    - Packet loss
    - Latency
    - Connection count
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        if config is None:
            config = {}
        
        self.sensitivity = config.get('anomaly_sensitivity', 'medium')
        self.forecast_horizon = config.get('forecast_horizon', 48)
        
        # Set contamination based on sensitivity
        contamination_map = {'low': 0.01, 'medium': 0.02, 'high': 0.05}
        contamination = contamination_map.get(self.sensitivity, 0.02)
        
        # Initialize components
        self.preprocessor = DataPreprocessor(config.get('preprocessing', {}))
        self.feature_engineer = FeatureEngineer(config.get('features', {}))
        
        self.anomaly_detector = IsolationForestDetector({
            'contamination': contamination,
            'n_estimators': 100
        })
        
        self.predictor = ProphetPredictor(config.get('prediction', {}))
        
        logger.info(f"Initialized Network Traffic Monitor (sensitivity: {self.sensitivity})")
    
    def analyze(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Complete analysis: anomaly detection + prediction
        
        Args:
            df: DataFrame with columns [timestamp, value]
        
        Returns:
            Analysis results
        """
        logger.info(f"Analyzing {len(df)} network traffic records")
        
        # Preprocess
        df_clean = self.preprocessor.preprocess(df)
        
        # Feature engineering
        df_features = self.feature_engineer.engineer_features(df_clean)
        
        # Anomaly detection
        feature_cols = [col for col in df_features.columns 
                       if col not in ['timestamp', 'metric_name', 'source']]
        X = df_features[feature_cols].values
        
        anomaly_result = self.anomaly_detector.detect_anomalies(X)
        
        # Prediction
        prediction_result = self.predictor.forecast(
            df_clean,
            'value',
            self.forecast_horizon
        )
        
        # Combine results
        result = {
            'use_case': 'network_traffic',
            'data_points': len(df),
            'anomalies': {
                'count': anomaly_result['anomaly_count'],
                'percentage': anomaly_result['anomaly_percentage'],
                'indices': anomaly_result['anomaly_indices']
            },
            'predictions': {
                'horizon': self.forecast_horizon,
                'forecast': prediction_result['forecast'].to_dict('records')
            },
            'summary': {
                'mean_value': float(df_clean['value'].mean()),
                'max_value': float(df_clean['value'].max()),
                'min_value': float(df_clean['value'].min()),
                'std_value': float(df_clean['value'].std())
            }
        }
        
        logger.info(f"Analysis complete: {anomaly_result['anomaly_count']} anomalies detected")
        return result
    
    def train(self, df: pd.DataFrame) -> None:
        """Train models on historical data"""
        df_clean = self.preprocessor.preprocess(df)
        df_features = self.feature_engineer.engineer_features(df_clean)
        
        feature_cols = [col for col in df_features.columns 
                       if col not in ['timestamp', 'metric_name', 'source']]
        X = df_features[feature_cols].values
        
        self.anomaly_detector.fit(X, feature_names=feature_cols)
        logger.info("Network traffic models trained")
