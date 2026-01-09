"""
ARIMA Time Series Predictor
Statistical approach for linear time series
Best for: Short-term predictions, stationary data
"""

import numpy as np
import pandas as pd
from typing import Dict, Any, Optional
from loguru import logger

try:
    from pmdarima import auto_arima
    from statsmodels.tsa.arima.model import ARIMA
    ARIMA_AVAILABLE = True
except ImportError:
    ARIMA_AVAILABLE = False
    logger.warning("pmdarima/statsmodels not available")


class ARIMAPredictor:
    """ARIMA-based time series predictor"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        if not ARIMA_AVAILABLE:
            raise ImportError("pmdarima and statsmodels required")
        
        if config is None:
            config = {}
        
        self.auto_order = config.get('auto_order', True)
        self.max_p = config.get('max_p', 5)
        self.max_d = config.get('max_d', 2)
        self.max_q = config.get('max_q', 5)
        self.order = config.get('order', None)
        
        self.model = None
        self.is_trained = False
        
        logger.info("Initialized ARIMA Predictor")
    
    def fit(self, y: np.ndarray) -> 'ARIMAPredictor':
        logger.info(f"Training ARIMA on {len(y)} samples")
        
        if self.auto_order:
            self.model = auto_arima(y, max_p=self.max_p, max_d=self.max_d, max_q=self.max_q,
                                   seasonal=False, stepwise=True, suppress_warnings=True)
            self.order = self.model.order
            logger.info(f"Auto-selected order: {self.order}")
        else:
            if self.order is None:
                self.order = (1, 1, 1)
            self.model = ARIMA(y, order=self.order).fit()
        
        self.is_trained = True
        logger.info("ARIMA training complete")
        return self
    
    def predict(self, steps: int = 1) -> np.ndarray:
        if not self.is_trained:
            raise ValueError("Model must be trained first")
        
        forecast = self.model.predict(n_periods=steps)
        return np.array(forecast)
    
    def save(self, path: str) -> None:
        import pickle
        with open(path, 'wb') as f:
            pickle.dump({'model': self.model, 'order': self.order}, f)
        logger.info(f"Model saved to {path}")
    
    @classmethod
    def load(cls, path: str) -> 'ARIMAPredictor':
        import pickle
        with open(path, 'rb') as f:
            data = pickle.load(f)
        
        predictor = cls({'order': data['order'], 'auto_order': False})
        predictor.model = data['model']
        predictor.is_trained = True
        return predictor
