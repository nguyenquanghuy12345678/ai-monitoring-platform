"""
LSTM Autoencoder for Anomaly Detection
Deep learning approach for sequence anomaly detection
Best for: Time series patterns, temporal dependencies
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
    logger.warning("TensorFlow not available, LSTM Autoencoder will have limited functionality")


class LSTMAutoencoder:
    """
    LSTM Autoencoder for time series anomaly detection
    
    Learns normal patterns and identifies deviations
    Good for capturing temporal dependencies in network traffic
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize LSTM Autoencoder
        
        Args:
            config: Configuration with:
                - sequence_length: Length of input sequences (default: 20)
                - encoding_dim: Latent space dimension (default: 16)
                - lstm_units: LSTM hidden units (default: 64)
                - epochs: Training epochs (default: 50)
                - batch_size: Batch size (default: 32)
                - learning_rate: Learning rate (default: 0.001)
                - threshold_percentile: Anomaly threshold percentile (default: 95)
        """
        if not TENSORFLOW_AVAILABLE:
            raise ImportError("TensorFlow required for LSTM Autoencoder")
        
        if config is None:
            config = {}
        
        self.sequence_length = config.get('sequence_length', 20)
        self.encoding_dim = config.get('encoding_dim', 16)
        self.lstm_units = config.get('lstm_units', 64)
        self.epochs = config.get('epochs', 50)
        self.batch_size = config.get('batch_size', 32)
        self.learning_rate = config.get('learning_rate', 0.001)
        self.threshold_percentile = config.get('threshold_percentile', 95)
        
        self.model = None
        self.threshold = None
        self.is_trained = False
        self.n_features = None
        
        logger.info(f"Initialized LSTM Autoencoder with sequence_length={self.sequence_length}")
    
    def _build_model(self, n_features: int) -> keras.Model:
        """
        Build LSTM Autoencoder architecture
        
        Args:
            n_features: Number of input features
        
        Returns:
            Keras model
        """
        # Encoder
        encoder_inputs = keras.Input(shape=(self.sequence_length, n_features))
        
        # LSTM layers
        x = layers.LSTM(self.lstm_units, return_sequences=True)(encoder_inputs)
        x = layers.Dropout(0.2)(x)
        x = layers.LSTM(self.encoding_dim, return_sequences=False)(x)
        
        # Repeat vector for decoder
        x = layers.RepeatVector(self.sequence_length)(x)
        
        # Decoder
        x = layers.LSTM(self.encoding_dim, return_sequences=True)(x)
        x = layers.Dropout(0.2)(x)
        x = layers.LSTM(self.lstm_units, return_sequences=True)(x)
        
        # Output
        decoder_outputs = layers.TimeDistributed(layers.Dense(n_features))(x)
        
        # Build model
        model = keras.Model(encoder_inputs, decoder_outputs)
        
        optimizer = keras.optimizers.Adam(learning_rate=self.learning_rate)
        model.compile(optimizer=optimizer, loss='mse')
        
        return model
    
    def _create_sequences(self, data: np.ndarray) -> np.ndarray:
        """
        Create sliding window sequences
        
        Args:
            data: Input data, shape (n_samples, n_features)
        
        Returns:
            Sequences, shape (n_sequences, sequence_length, n_features)
        """
        n_samples = len(data)
        sequences = []
        
        for i in range(n_samples - self.sequence_length + 1):
            sequences.append(data[i:i + self.sequence_length])
        
        return np.array(sequences)
    
    def fit(
        self,
        X: np.ndarray,
        validation_split: float = 0.1,
        verbose: int = 1
    ) -> 'LSTMAutoencoder':
        """
        Train the autoencoder on normal data
        
        Args:
            X: Training data, shape (n_samples, n_features)
            validation_split: Validation data proportion
            verbose: Verbosity level
        
        Returns:
            self
        """
        logger.info(f"Training LSTM Autoencoder on {X.shape[0]} samples, {X.shape[1]} features")
        
        self.n_features = X.shape[1]
        
        # Normalize data
        self.mean = X.mean(axis=0)
        self.std = X.std(axis=0) + 1e-8
        X_normalized = (X - self.mean) / self.std
        
        # Create sequences
        X_sequences = self._create_sequences(X_normalized)
        logger.info(f"Created {len(X_sequences)} sequences")
        
        # Build model
        self.model = self._build_model(self.n_features)
        
        if verbose:
            self.model.summary()
        
        # Callbacks
        callbacks = [
            keras.callbacks.EarlyStopping(
                monitor='val_loss',
                patience=5,
                restore_best_weights=True
            ),
            keras.callbacks.ReduceLROnPlateau(
                monitor='val_loss',
                factor=0.5,
                patience=3,
                min_lr=1e-6
            )
        ]
        
        # Train
        history = self.model.fit(
            X_sequences,
            X_sequences,
            epochs=self.epochs,
            batch_size=self.batch_size,
            validation_split=validation_split,
            callbacks=callbacks,
            verbose=verbose
        )
        
        # Calculate reconstruction errors for threshold
        reconstructions = self.model.predict(X_sequences, verbose=0)
        errors = np.mean(np.square(X_sequences - reconstructions), axis=(1, 2))
        self.threshold = np.percentile(errors, self.threshold_percentile)
        
        self.is_trained = True
        
        logger.info(f"Training complete. Threshold: {self.threshold:.6f}")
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
        
        scores = self.predict_proba(X)
        predictions = np.where(scores > self.threshold, -1, 1)
        
        return predictions
    
    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        """
        Get reconstruction errors (anomaly scores)
        
        Args:
            X: Data to score, shape (n_samples, n_features)
        
        Returns:
            Array of reconstruction errors
        """
        if not self.is_trained:
            raise ValueError("Model must be trained before prediction")
        
        # Normalize
        X_normalized = (X - self.mean) / self.std
        
        # Create sequences
        X_sequences = self._create_sequences(X_normalized)
        
        # Reconstruct
        reconstructions = self.model.predict(X_sequences, verbose=0)
        
        # Calculate errors
        errors = np.mean(np.square(X_sequences - reconstructions), axis=(1, 2))
        
        # Pad to match original length
        padded_errors = np.concatenate([
            np.full(self.sequence_length - 1, errors[0]),
            errors
        ])
        
        return padded_errors
    
    def detect_anomalies(
        self,
        X: np.ndarray,
        return_scores: bool = True
    ) -> Dict[str, Any]:
        """
        Comprehensive anomaly detection
        
        Args:
            X: Data to analyze
            return_scores: Whether to return reconstruction errors
        
        Returns:
            Dictionary with anomaly detection results
        """
        predictions = self.predict(X)
        anomaly_mask = predictions == -1
        anomaly_indices = np.where(anomaly_mask)[0]
        
        result = {
            'predictions': predictions,
            'anomaly_indices': anomaly_indices.tolist(),
            'anomaly_count': int(anomaly_mask.sum()),
            'anomaly_percentage': float(anomaly_mask.mean() * 100),
            'threshold': float(self.threshold)
        }
        
        if return_scores:
            result['scores'] = self.predict_proba(X)
        
        logger.info(f"Detected {result['anomaly_count']} anomalies ({result['anomaly_percentage']:.2f}%)")
        
        return result
    
    def save(self, path: str) -> None:
        """
        Save model to disk
        
        Args:
            path: Directory path to save model
        """
        path = Path(path)
        path.mkdir(parents=True, exist_ok=True)
        
        # Save Keras model
        self.model.save(path / 'model.h5')
        
        # Save additional data
        import pickle
        metadata = {
            'threshold': self.threshold,
            'mean': self.mean,
            'std': self.std,
            'is_trained': self.is_trained,
            'n_features': self.n_features,
            'config': {
                'sequence_length': self.sequence_length,
                'encoding_dim': self.encoding_dim,
                'lstm_units': self.lstm_units,
                'threshold_percentile': self.threshold_percentile
            }
        }
        
        with open(path / 'metadata.pkl', 'wb') as f:
            pickle.dump(metadata, f)
        
        logger.info(f"Model saved to {path}")
    
    @classmethod
    def load(cls, path: str) -> 'LSTMAutoencoder':
        """
        Load model from disk
        
        Args:
            path: Directory path to load model from
        
        Returns:
            Loaded detector instance
        """
        path = Path(path)
        
        # Load metadata
        import pickle
        with open(path / 'metadata.pkl', 'rb') as f:
            metadata = pickle.load(f)
        
        # Create instance
        detector = cls(metadata['config'])
        
        # Load Keras model
        detector.model = keras.models.load_model(path / 'model.h5')
        detector.threshold = metadata['threshold']
        detector.mean = metadata['mean']
        detector.std = metadata['std']
        detector.is_trained = metadata['is_trained']
        detector.n_features = metadata['n_features']
        
        logger.info(f"Model loaded from {path}")
        return detector
