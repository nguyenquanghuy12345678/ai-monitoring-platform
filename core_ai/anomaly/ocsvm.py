"""
One-Class SVM Anomaly Detector
Kernel-based anomaly detection
Best for: Small to medium datasets, clear boundaries
"""

import numpy as np
import pandas as pd
from sklearn.svm import OneClassSVM
from sklearn.preprocessing import StandardScaler
from typing import Dict, Any, Optional
import joblib
from pathlib import Path
from loguru import logger


class OCSVMDetector:
    """
    One-Class SVM based anomaly detector
    
    Uses kernel methods to find decision boundary around normal data
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize One-Class SVM detector
        
        Args:
            config: Configuration with:
                - kernel: Kernel type ('rbf', 'linear', 'poly') (default: 'rbf')
                - nu: Upper bound on fraction of outliers (default: 0.02)
                - gamma: Kernel coefficient (default: 'auto')
        """
        if config is None:
            config = {}
        
        self.kernel = config.get('kernel', 'rbf')
        self.nu = config.get('nu', 0.02)
        self.gamma = config.get('gamma', 'auto')
        
        self.model = OneClassSVM(
            kernel=self.kernel,
            nu=self.nu,
            gamma=self.gamma
        )
        
        self.scaler = StandardScaler()
        self.is_trained = False
        
        logger.info(f"Initialized One-Class SVM with kernel={self.kernel}, nu={self.nu}")
    
    def fit(self, X: np.ndarray) -> 'OCSVMDetector':
        """
        Train the model
        
        Args:
            X: Training data, shape (n_samples, n_features)
        
        Returns:
            self
        """
        logger.info(f"Training One-Class SVM on {X.shape[0]} samples")
        
        X_scaled = self.scaler.fit_transform(X)
        self.model.fit(X_scaled)
        
        self.is_trained = True
        logger.info("One-Class SVM training complete")
        
        return self
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """
        Predict anomalies
        
        Args:
            X: Data to predict
        
        Returns:
            Array of predictions: 1 for normal, -1 for anomaly
        """
        if not self.is_trained:
            raise ValueError("Model must be trained before prediction")
        
        X_scaled = self.scaler.transform(X)
        predictions = self.model.predict(X_scaled)
        
        return predictions
    
    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        """
        Get decision function values
        
        Args:
            X: Data to score
        
        Returns:
            Array of decision scores (lower = more anomalous)
        """
        if not self.is_trained:
            raise ValueError("Model must be trained before prediction")
        
        X_scaled = self.scaler.transform(X)
        scores = self.model.decision_function(X_scaled)
        
        return scores
    
    def detect_anomalies(self, X: np.ndarray, return_scores: bool = True) -> Dict[str, Any]:
        """
        Detect anomalies with detailed results
        
        Args:
            X: Data to analyze
            return_scores: Whether to return scores
        
        Returns:
            Dictionary with detection results
        """
        predictions = self.predict(X)
        anomaly_mask = predictions == -1
        anomaly_indices = np.where(anomaly_mask)[0]
        
        result = {
            'predictions': predictions,
            'anomaly_indices': anomaly_indices.tolist(),
            'anomaly_count': int(anomaly_mask.sum()),
            'anomaly_percentage': float(anomaly_mask.mean() * 100)
        }
        
        if return_scores:
            result['scores'] = self.predict_proba(X)
        
        logger.info(f"Detected {result['anomaly_count']} anomalies")
        
        return result
    
    def save(self, path: str) -> None:
        """Save model to disk"""
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        
        model_data = {
            'model': self.model,
            'scaler': self.scaler,
            'is_trained': self.is_trained,
            'config': {
                'kernel': self.kernel,
                'nu': self.nu,
                'gamma': self.gamma
            }
        }
        
        joblib.dump(model_data, path)
        logger.info(f"Model saved to {path}")
    
    @classmethod
    def load(cls, path: str) -> 'OCSVMDetector':
        """Load model from disk"""
        model_data = joblib.load(path)
        
        detector = cls(model_data['config'])
        detector.model = model_data['model']
        detector.scaler = model_data['scaler']
        detector.is_trained = model_data['is_trained']
        
        logger.info(f"Model loaded from {path}")
        return detector
