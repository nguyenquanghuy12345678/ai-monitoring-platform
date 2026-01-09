"""
LSTM Predictor for Time Series Forecasting
Deep learning approach for sequence prediction
Best for: Complex patterns, multi-step ahead forecasting
"""

import numpy as np
import pandas as pd
from typing import Dict, Any, Optional, Tuple
from pathlib import Path
from loguru import logger

try:
    import tensorflow as tf
    from tensorflow import keras
    from tensorflow.keras import layers
    TENSORFLOW_AVAILABLE = True
except ImportError:
    TENSORFLOW_AVAILABLE = False


class LSTMPredictor:
    """LSTM-based time series predictor"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        if not TENSORFLOW_AVAILABLE:
            raise ImportError("TensorFlow required")
        
        if config is None:
            config = {}
        
        self.sequence_length = config.get('sequence_length', 24)
        self.hidden_units = config.get('hidden_units', 64)
        self.epochs = config.get('epochs', 100)
        self.batch_size = config.get('batch_size', 32)
        self.dropout_rate = config.get('dropout_rate', 0.2)
        self.learning_rate = config.get('learning_rate', 0.001)
        
        self.model = None
        self.is_trained = False
        
        logger.info(f"Initialized LSTM Predictor")
    
    def _build_model(self, n_features: int) -> keras.Model:
        model = keras.Sequential([
            layers.LSTM(self.hidden_units, return_sequences=True, 
                       input_shape=(self.sequence_length, n_features)),
            layers.Dropout(self.dropout_rate),
            layers.LSTM(self.hidden_units // 2, return_sequences=False),
            layers.Dropout(self.dropout_rate),
            layers.Dense(32, activation='relu'),
            layers.Dense(n_features)
        ])
        
        optimizer = keras.optimizers.Adam(learning_rate=self.learning_rate)
        model.compile(optimizer=optimizer, loss='mse', metrics=['mae'])
        
        return model
    
    def _create_sequences(self, data: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        X, y = [], []
        for i in range(len(data) - self.sequence_length):
            X.append(data[i:i + self.sequence_length])
            y.append(data[i + self.sequence_length])
        return np.array(X), np.array(y)
    
    def fit(self, X: np.ndarray, validation_split: float = 0.1) -> 'LSTMPredictor':
        logger.info(f"Training LSTM on {X.shape[0]} samples")
        
        self.n_features = X.shape[1] if len(X.shape) > 1 else 1
        if len(X.shape) == 1:
            X = X.reshape(-1, 1)
        
        self.mean = X.mean(axis=0)
        self.std = X.std(axis=0) + 1e-8
        X_normalized = (X - self.mean) / self.std
        
        X_seq, y_seq = self._create_sequences(X_normalized)
        
        self.model = self._build_model(self.n_features)
        
        callbacks = [
            keras.callbacks.EarlyStopping(monitor='val_loss', patience=10, restore_best_weights=True),
            keras.callbacks.ReduceLROnPlateau(monitor='val_loss', factor=0.5, patience=5)
        ]
        
        self.model.fit(X_seq, y_seq, epochs=self.epochs, batch_size=self.batch_size,
                      validation_split=validation_split, callbacks=callbacks, verbose=1)
        
        self.is_trained = True
        logger.info("LSTM training complete")
        return self
    
    def predict(self, X: np.ndarray, steps: int = 1) -> np.ndarray:
        if not self.is_trained:
            raise ValueError("Model must be trained first")
        
        if len(X.shape) == 1:
            X = X.reshape(-1, 1)
        
        X_normalized = (X - self.mean) / self.std
        predictions = []
        
        current_sequence = X_normalized[-self.sequence_length:]
        
        for _ in range(steps):
            pred = self.model.predict(current_sequence.reshape(1, self.sequence_length, self.n_features), verbose=0)
            predictions.append(pred[0])
            current_sequence = np.vstack([current_sequence[1:], pred[0]])
        
        predictions = np.array(predictions)
        predictions = predictions * self.std + self.mean
        
        return predictions.squeeze()
    
    def save(self, path: str) -> None:
        path = Path(path)
        path.mkdir(parents=True, exist_ok=True)
        self.model.save(path / 'model.h5')
        
        import pickle
        with open(path / 'metadata.pkl', 'wb') as f:
            pickle.dump({'mean': self.mean, 'std': self.std, 'n_features': self.n_features,
                        'sequence_length': self.sequence_length}, f)
        logger.info(f"Model saved to {path}")
    
    @classmethod
    def load(cls, path: str) -> 'LSTMPredictor':
        import pickle
        path = Path(path)
        
        with open(path / 'metadata.pkl', 'rb') as f:
            metadata = pickle.load(f)
        
        predictor = cls({'sequence_length': metadata['sequence_length']})
        predictor.model = keras.models.load_model(path / 'model.h5')
        predictor.mean = metadata['mean']
        predictor.std = metadata['std']
        predictor.n_features = metadata['n_features']
        predictor.is_trained = True
        
        return predictor
