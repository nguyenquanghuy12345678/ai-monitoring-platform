#!/usr/bin/env python3
"""
Train Prediction Models
"""

import sys
import yaml
import pandas as pd
import numpy as np
from pathlib import Path
from loguru import logger

sys.path.append(str(Path(__file__).parent.parent))

from core_ai.prediction import ProphetPredictor, LSTMPredictor, ARIMAPredictor
from core_ai.preprocessing import DataPreprocessor
from core_ai.evaluation import PredictionMetrics

def load_config():
    config_path = Path(__file__).parent.parent / 'src' / 'config' / 'config.yaml'
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)

def train_prophet(df: pd.DataFrame, config: dict) -> ProphetPredictor:
    logger.info("Training Prophet...")
    predictor = ProphetPredictor(config['prediction']['prophet'])
    predictor.fit(df, 'value')
    return predictor

def train_lstm(df: pd.DataFrame, config: dict) -> LSTMPredictor:
    logger.info("Training LSTM Predictor...")
    predictor = LSTMPredictor(config['prediction']['lstm_predictor'])
    predictor.fit(df['value'].values, validation_split=0.1)
    return predictor

def train_arima(df: pd.DataFrame, config: dict) -> ARIMAPredictor:
    logger.info("Training ARIMA...")
    predictor = ARIMAPredictor(config['prediction']['arima'])
    predictor.fit(df['value'].values)
    return predictor

def evaluate_predictions(y_true: np.ndarray, y_pred: np.ndarray):
    metrics = PredictionMetrics.calculate(y_true, y_pred)
    logger.info(f"Prediction Metrics: {metrics}")
    return metrics

def main():
    logger.add("logs/train_prediction.log", rotation="10 MB")
    logger.info("Starting Prediction Model Training")
    
    config = load_config()
    
    data_path = Path(__file__).parent.parent / 'data' / 'processed' / 'training_data.csv'
    if not data_path.exists():
        logger.error(f"Training data not found: {data_path}")
        return
    
    df = pd.read_csv(data_path)
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    
    # Preprocessing
    preprocessor = DataPreprocessor(config['preprocessing'])
    df_clean = preprocessor.preprocess(df)
    
    # Split train/test (80/20)
    split_idx = int(len(df_clean) * 0.8)
    df_train = df_clean[:split_idx]
    df_test = df_clean[split_idx:]
    
    logger.info(f"Train: {len(df_train)}, Test: {len(df_test)}")
    
    # Train Prophet
    if config['prediction']['prophet']['enabled']:
        prophet = train_prophet(df_train, config)
        predictions = prophet.predict(len(df_test))
        
        y_test = df_test['value'].values
        y_pred = predictions['prediction'].values[-len(df_test):]
        evaluate_predictions(y_test, y_pred)
        
        model_path = Path(__file__).parent.parent / 'models' / 'prediction' / 'prophet.pkl'
        prophet.save(str(model_path))
        logger.info(f"Prophet saved to {model_path}")
    
    # Train LSTM
    if config['prediction']['lstm_predictor']['enabled']:
        try:
            lstm = train_lstm(df_train, config)
            model_path = Path(__file__).parent.parent / 'models' / 'prediction' / 'lstm'
            lstm.save(str(model_path))
            logger.info(f"LSTM saved to {model_path}")
        except ImportError:
            logger.warning("TensorFlow not available, skipping LSTM")
    
    logger.info("Training Complete!")

if __name__ == "__main__":
    main()
