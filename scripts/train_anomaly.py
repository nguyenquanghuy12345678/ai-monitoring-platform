#!/usr/bin/env python3
"""
Train Anomaly Detection Models
"""

import sys
import yaml
import pandas as pd
import numpy as np
from pathlib import Path
from loguru import logger
from datetime import datetime

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from core_ai.anomaly import IsolationForestDetector, LSTMAutoencoder
from core_ai.preprocessing import DataPreprocessor, FeatureEngineer
from core_ai.evaluation import AnomalyMetrics

def load_config():
    """Load configuration"""
    config_path = Path(__file__).parent.parent / 'src' / 'config' / 'config.yaml'
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)

def load_training_data(data_path: str) -> pd.DataFrame:
    """Load training data from CSV"""
    logger.info(f"Loading training data from {data_path}")
    df = pd.read_csv(data_path)
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    return df

def train_isolation_forest(X: np.ndarray, config: dict) -> IsolationForestDetector:
    """Train Isolation Forest model"""
    logger.info("Training Isolation Forest...")
    
    detector = IsolationForestDetector(config['anomaly_detection']['isolation_forest'])
    detector.fit(X)
    
    return detector

def train_lstm_autoencoder(X: np.ndarray, config: dict) -> LSTMAutoencoder:
    """Train LSTM Autoencoder"""
    logger.info("Training LSTM Autoencoder...")
    
    detector = LSTMAutoencoder(config['anomaly_detection']['lstm_autoencoder'])
    detector.fit(X, validation_split=0.1, verbose=1)
    
    return detector

def evaluate_model(detector, X: np.ndarray, y_true: np.ndarray = None):
    """Evaluate model performance"""
    logger.info("Evaluating model...")
    
    result = detector.detect_anomalies(X)
    logger.info(f"Detected {result['anomaly_count']} anomalies ({result['anomaly_percentage']:.2f}%)")
    
    if y_true is not None:
        metrics = AnomalyMetrics.calculate(y_true, result['predictions'])
        logger.info(f"Metrics: {metrics}")
        return metrics
    
    return None

def main():
    """Main training pipeline"""
    logger.add("logs/train_anomaly.log", rotation="10 MB")
    logger.info("=" * 50)
    logger.info("Starting Anomaly Detection Training")
    logger.info("=" * 50)
    
    # Load configuration
    config = load_config()
    
    # Load data
    data_path = Path(__file__).parent.parent / 'data' / 'processed' / 'training_data.csv'
    
    if not data_path.exists():
        logger.error(f"Training data not found: {data_path}")
        logger.info("Please prepare training data first")
        return
    
    df = load_training_data(str(data_path))
    logger.info(f"Loaded {len(df)} samples")
    
    # Preprocessing
    preprocessor = DataPreprocessor(config['preprocessing'])
    df_clean = preprocessor.preprocess(df)
    
    # Feature engineering
    feature_engineer = FeatureEngineer(config['preprocessing']['features'])
    df_features = feature_engineer.engineer_features(df_clean)
    
    # Prepare features
    feature_cols = [col for col in df_features.columns 
                   if col not in ['timestamp', 'metric_name', 'source', 'value']]
    X = df_features[feature_cols].values
    
    logger.info(f"Feature shape: {X.shape}")
    
    # Train Isolation Forest
    if config['anomaly_detection']['isolation_forest']['enabled']:
        iforest = train_isolation_forest(X, config)
        evaluate_model(iforest, X)
        
        # Save model
        model_path = Path(__file__).parent.parent / 'models' / 'anomaly' / 'isolation_forest.pkl'
        iforest.save(str(model_path))
        logger.info(f"Isolation Forest saved to {model_path}")
    
    # Train LSTM Autoencoder
    if config['anomaly_detection']['lstm_autoencoder']['enabled']:
        try:
            lstm_ae = train_lstm_autoencoder(X, config)
            evaluate_model(lstm_ae, X)
            
            # Save model
            model_path = Path(__file__).parent.parent / 'models' / 'anomaly' / 'lstm_autoencoder'
            lstm_ae.save(str(model_path))
            logger.info(f"LSTM Autoencoder saved to {model_path}")
        
        except ImportError:
            logger.warning("TensorFlow not available, skipping LSTM Autoencoder")
    
    logger.info("=" * 50)
    logger.info("Training Complete!")
    logger.info("=" * 50)

if __name__ == "__main__":
    main()
