"""
Feature Engineering
Create meaningful features from raw time series data
"""

import numpy as np
import pandas as pd
from typing import List, Optional, Dict, Any
from loguru import logger


class FeatureEngineer:
    """Generate features from time series data"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        if config is None:
            config = {}
        
        self.rolling_windows = config.get('rolling_windows', [5, 10, 30])
        self.statistical_features = config.get('statistical_features', ['mean', 'std', 'min', 'max'])
        self.temporal_features = config.get('temporal_features', ['hour', 'day_of_week', 'is_weekend'])
    
    def add_rolling_features(self, df: pd.DataFrame, value_col: str = 'value') -> pd.DataFrame:
        """Add rolling window statistics"""
        df = df.copy()
        
        for window in self.rolling_windows:
            if 'mean' in self.statistical_features:
                df[f'rolling_mean_{window}'] = df[value_col].rolling(window).mean()
            if 'std' in self.statistical_features:
                df[f'rolling_std_{window}'] = df[value_col].rolling(window).std()
            if 'min' in self.statistical_features:
                df[f'rolling_min_{window}'] = df[value_col].rolling(window).min()
            if 'max' in self.statistical_features:
                df[f'rolling_max_{window}'] = df[value_col].rolling(window).max()
        
        return df
    
    def add_temporal_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add time-based features"""
        df = df.copy()
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        if 'hour' in self.temporal_features:
            df['hour'] = df['timestamp'].dt.hour
        if 'day_of_week' in self.temporal_features:
            df['day_of_week'] = df['timestamp'].dt.dayofweek
        if 'is_weekend' in self.temporal_features:
            df['is_weekend'] = (df['timestamp'].dt.dayofweek >= 5).astype(int)
        
        return df
    
    def add_lag_features(self, df: pd.DataFrame, value_col: str = 'value', lags: List[int] = [1, 2, 3]) -> pd.DataFrame:
        """Add lagged values"""
        df = df.copy()
        for lag in lags:
            df[f'lag_{lag}'] = df[value_col].shift(lag)
        return df
    
    def engineer_features(self, df: pd.DataFrame, value_col: str = 'value') -> pd.DataFrame:
        """Apply all feature engineering"""
        df = self.add_rolling_features(df, value_col)
        df = self.add_temporal_features(df)
        df = self.add_lag_features(df, value_col)
        df = df.dropna().reset_index(drop=True)
        
        logger.info(f"Engineered features. Final shape: {df.shape}")
        return df
