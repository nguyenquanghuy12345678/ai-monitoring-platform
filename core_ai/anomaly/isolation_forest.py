"""
Isolation Forest Anomaly Detector
Fast, unsupervised anomaly detection for time series data
Best for: Network traffic, multi-dimensional metrics
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from typing import Dict, Any, Tuple, Optional
import joblib
from pathlib import Path
from loguru import logger


class IsolationForestDetector:
    """
    Isolation Forest based anomaly detector
    
    Advantages:
    - No labels required
    - Fast training and prediction
    - Works well with high-dimensional data
    - Effective for network traffic patterns
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize Isolation Forest detector
        
        Args:
            config: Configuration dictionary with:
                - contamination: Expected proportion of anomalies (default: 0.02)
                - n_estimators: Number of trees (default: 100)
                - max_samples: Samples per tree (default: 256)
                - random_state: Random seed (default: 42)
        """
        if config is None:
            config = {}
        
        self.contamination = config.get('contamination', 0.02)
        self.n_estimators = config.get('n_estimators', 100)
        self.max_samples = config.get('max_samples', 256)
        self.random_state = config.get('random_state', 42)
        
        self.model = IsolationForest(
            contamination=self.contamination,
            n_estimators=self.n_estimators,
            max_samples=self.max_samples,
            random_state=self.random_state,
            n_jobs=-1
        )
        
        self.scaler = StandardScaler()
        self.is_trained = False
        
        logger.info(f"Initialized IsolationForest with contamination={self.contamination}")
    
    def fit(self, X: np.ndarray, feature_names: Optional[list] = None) -> 'IsolationForestDetector':
        """
        Train the model on normal data
        
        Args:
            X: Training data, shape (n_samples, n_features)
            feature_names: Optional list of feature names
        
        Returns:
            self
        """
        logger.info(f"Training Isolation Forest on {X.shape[0]} samples, {X.shape[1]} features")
        
        # Normalize features
        X_scaled = self.scaler.fit_transform(X)
        
        # Train model
        self.model.fit(X_scaled)
        
        self.is_trained = True
        self.feature_names = feature_names
        
        logger.info("Isolation Forest training complete")
        return self
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """
        Predict anomalies
        
        Args:
            X: Data to predict, shape (n_samples, n_features)
        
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
        Get anomaly scores (lower = more anomalous)
        
        Args:
            X: Data to score, shape (n_samples, n_features)
        
        Returns:
            Array of anomaly scores
        """
        if not self.is_trained:
            raise ValueError("Model must be trained before prediction")
        
        X_scaled = self.scaler.transform(X)
        scores = self.model.score_samples(X_scaled)
        
        return scores
    
    def detect_anomalies(
        self,
        X: np.ndarray,
        return_scores: bool = True
    ) -> Dict[str, Any]:
        """
        Comprehensive anomaly detection
        
        Args:
            X: Data to analyze
            return_scores: Whether to return anomaly scores
        
        Returns:
            Dictionary with:
                - predictions: Binary predictions (1=normal, -1=anomaly)
                - anomaly_indices: Indices of detected anomalies
                - anomaly_count: Number of anomalies
                - anomaly_percentage: Percentage of anomalies
                - scores: Anomaly scores (if requested)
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
        
        logger.info(f"Detected {result['anomaly_count']} anomalies ({result['anomaly_percentage']:.2f}%)")
        
        return result
    
    def fit_predict(self, X: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """
        Train and predict in one step
        
        Args:
            X: Training data
        
        Returns:
            Tuple of (predictions, scores)
        """
        self.fit(X)
        predictions = self.predict(X)
        scores = self.predict_proba(X)
        
        return predictions, scores
    
    def get_feature_importance(self, X: np.ndarray, n_samples: int = 100) -> pd.DataFrame:
        """
        Estimate feature importance using permutation
        
        Args:
            X: Data to analyze
            n_samples: Number of samples to use
        
        Returns:
            DataFrame with feature importance scores
        """
        if not self.is_trained:
            raise ValueError("Model must be trained first")
        
        if X.shape[0] > n_samples:
            indices = np.random.choice(X.shape[0], n_samples, replace=False)
            X_sample = X[indices]
        else:
            X_sample = X
        
        baseline_scores = self.predict_proba(X_sample)
        baseline_mean = baseline_scores.mean()
        
        importance_scores = []
        
        for feature_idx in range(X_sample.shape[1]):
            X_permuted = X_sample.copy()
            np.random.shuffle(X_permuted[:, feature_idx])
            
            permuted_scores = self.predict_proba(X_permuted)
            permuted_mean = permuted_scores.mean()
            
            importance = abs(baseline_mean - permuted_mean)
            importance_scores.append(importance)
        
        feature_names = self.feature_names if self.feature_names else [f'feature_{i}' for i in range(X.shape[1])]
        
        df = pd.DataFrame({
            'feature': feature_names,
            'importance': importance_scores
        }).sort_values('importance', ascending=False)
        
        return df
    
    def save(self, path: str) -> None:
        """
        Save model to disk
        
        Args:
            path: File path to save model
        """
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        
        model_data = {
            'model': self.model,
            'scaler': self.scaler,
            'is_trained': self.is_trained,
            'feature_names': self.feature_names,
            'config': {
                'contamination': self.contamination,
                'n_estimators': self.n_estimators,
                'max_samples': self.max_samples,
                'random_state': self.random_state
            }
        }
        
        joblib.dump(model_data, path)
        logger.info(f"Model saved to {path}")
    
    @classmethod
    def load(cls, path: str) -> 'IsolationForestDetector':
        """
        Load model from disk
        
        Args:
            path: File path to load model from
        
        Returns:
            Loaded detector instance
        """
        model_data = joblib.load(path)
        
        detector = cls(model_data['config'])
        detector.model = model_data['model']
        detector.scaler = model_data['scaler']
        detector.is_trained = model_data['is_trained']
        detector.feature_names = model_data.get('feature_names')
        
        logger.info(f"Model loaded from {path}")
        return detector
