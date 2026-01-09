"""
Prophet-based Time Series Forecasting
Automatic seasonality detection and trend analysis
Best for: Long-term predictions, data with strong seasonality
"""

import numpy as np
import pandas as pd
from typing import Dict, Any, Optional, Tuple
from pathlib import Path
from loguru import logger

try:
    from prophet import Prophet
    PROPHET_AVAILABLE = True
except ImportError:
    PROPHET_AVAILABLE = False
    logger.warning("Prophet not available")


class ProphetPredictor:
    """
    Facebook Prophet based predictor
    
    Automatically handles:
    - Trend changes
    - Yearly/weekly/daily seasonality
    - Holidays
    - Missing data
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize Prophet predictor
        
        Args:
            config: Configuration with:
                - seasonality_mode: 'additive' or 'multiplicative' (default: 'multiplicative')
                - changepoint_prior_scale: Trend flexibility (default: 0.05)
                - seasonality_prior_scale: Seasonality strength (default: 10.0)
                - daily_seasonality: Enable daily patterns (default: True)
                - weekly_seasonality: Enable weekly patterns (default: True)
                - yearly_seasonality: Enable yearly patterns (default: False)
        """
        if not PROPHET_AVAILABLE:
            raise ImportError("Prophet package required")
        
        if config is None:
            config = {}
        
        self.seasonality_mode = config.get('seasonality_mode', 'multiplicative')
        self.changepoint_prior_scale = config.get('changepoint_prior_scale', 0.05)
        self.seasonality_prior_scale = config.get('seasonality_prior_scale', 10.0)
        self.daily_seasonality = config.get('daily_seasonality', True)
        self.weekly_seasonality = config.get('weekly_seasonality', True)
        self.yearly_seasonality = config.get('yearly_seasonality', False)
        
        self.model = None
        self.is_trained = False
        
        logger.info(f"Initialized Prophet with seasonality_mode={self.seasonality_mode}")
    
    def fit(self, df: pd.DataFrame, target_column: str = 'value') -> 'ProphetPredictor':
        """
        Train Prophet model
        
        Args:
            df: DataFrame with 'timestamp' and target columns
            target_column: Name of column to predict
        
        Returns:
            self
        """
        logger.info(f"Training Prophet on {len(df)} samples")
        
        # Prepare data in Prophet format
        prophet_df = pd.DataFrame({
            'ds': pd.to_datetime(df['timestamp']),
            'y': df[target_column]
        })
        
        # Initialize model
        self.model = Prophet(
            seasonality_mode=self.seasonality_mode,
            changepoint_prior_scale=self.changepoint_prior_scale,
            seasonality_prior_scale=self.seasonality_prior_scale,
            daily_seasonality=self.daily_seasonality,
            weekly_seasonality=self.weekly_seasonality,
            yearly_seasonality=self.yearly_seasonality
        )
        
        # Fit model
        self.model.fit(prophet_df)
        
        self.is_trained = True
        logger.info("Prophet training complete")
        
        return self
    
    def predict(self, periods: int, freq: str = '5min') -> pd.DataFrame:
        """
        Make future predictions
        
        Args:
            periods: Number of periods to predict
            freq: Frequency string (e.g., '5min', '1H', '1D')
        
        Returns:
            DataFrame with predictions and confidence intervals
        """
        if not self.is_trained:
            raise ValueError("Model must be trained before prediction")
        
        # Create future dataframe
        future = self.model.make_future_dataframe(periods=periods, freq=freq)
        
        # Make predictions
        forecast = self.model.predict(future)
        
        # Return relevant columns
        result = forecast[['ds', 'yhat', 'yhat_lower', 'yhat_upper']].copy()
        result.columns = ['timestamp', 'prediction', 'lower_bound', 'upper_bound']
        
        logger.info(f"Generated {periods} predictions")
        
        return result
    
    def forecast(
        self,
        df: pd.DataFrame,
        target_column: str,
        forecast_horizon: int,
        freq: str = '5min'
    ) -> Dict[str, Any]:
        """
        Complete forecast workflow
        
        Args:
            df: Historical data
            target_column: Target column name
            forecast_horizon: Number of periods to forecast
            freq: Frequency string
        
        Returns:
            Dictionary with forecast results
        """
        # Train
        self.fit(df, target_column)
        
        # Predict
        predictions = self.predict(forecast_horizon, freq)
        
        # Get only future predictions
        last_timestamp = pd.to_datetime(df['timestamp']).max()
        future_predictions = predictions[predictions['timestamp'] > last_timestamp]
        
        result = {
            'forecast': future_predictions,
            'horizon': forecast_horizon,
            'last_train_timestamp': last_timestamp,
            'forecast_start': future_predictions['timestamp'].min(),
            'forecast_end': future_predictions['timestamp'].max()
        }
        
        return result
    
    def get_components(self) -> pd.DataFrame:
        """
        Get trend and seasonality components
        
        Returns:
            DataFrame with decomposed components
        """
        if not self.is_trained:
            raise ValueError("Model must be trained first")
        
        # Get forecast with components
        future = self.model.make_future_dataframe(periods=0)
        forecast = self.model.predict(future)
        
        components = ['ds', 'trend']
        if self.daily_seasonality:
            components.append('daily')
        if self.weekly_seasonality:
            components.append('weekly')
        if self.yearly_seasonality:
            components.append('yearly')
        
        return forecast[components]
    
    def save(self, path: str) -> None:
        """
        Save model to disk
        
        Args:
            path: File path
        """
        import pickle
        
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        
        model_data = {
            'model': self.model,
            'is_trained': self.is_trained,
            'config': {
                'seasonality_mode': self.seasonality_mode,
                'changepoint_prior_scale': self.changepoint_prior_scale,
                'seasonality_prior_scale': self.seasonality_prior_scale,
                'daily_seasonality': self.daily_seasonality,
                'weekly_seasonality': self.weekly_seasonality,
                'yearly_seasonality': self.yearly_seasonality
            }
        }
        
        with open(path, 'wb') as f:
            pickle.dump(model_data, f)
        
        logger.info(f"Model saved to {path}")
    
    @classmethod
    def load(cls, path: str) -> 'ProphetPredictor':
        """
        Load model from disk
        
        Args:
            path: File path
        
        Returns:
            Loaded predictor
        """
        import pickle
        
        with open(path, 'rb') as f:
            model_data = pickle.load(f)
        
        predictor = cls(model_data['config'])
        predictor.model = model_data['model']
        predictor.is_trained = model_data['is_trained']
        
        logger.info(f"Model loaded from {path}")
        return predictor
