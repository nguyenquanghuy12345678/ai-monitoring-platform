"""
Data Preprocessing
Clean, resample, and prepare time series data for AI models
"""

import numpy as np
import pandas as pd
from typing import Optional, Dict, Any
from loguru import logger


class DataPreprocessor:
    """Preprocess time series data for AI models"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        if config is None:
            config = {}
        
        self.resample_interval = config.get('resample_interval', '5min')
        self.fill_method = config.get('fill_method', 'ffill')
        self.outlier_method = config.get('outlier_method', 'iqr')
        self.outlier_threshold = config.get('outlier_threshold', 3.0)
    
    def clean(self, df: pd.DataFrame) -> pd.DataFrame:
        """Remove duplicates and handle missing values"""
        df = df.copy()
        df = df.drop_duplicates(subset=['timestamp'], keep='last')
        df = df.sort_values('timestamp').reset_index(drop=True)
        
        missing_count = df['value'].isna().sum()
        if missing_count > 0:
            logger.info(f"Filling {missing_count} missing values")
            if self.fill_method == 'ffill':
                df['value'] = df['value'].fillna(method='ffill')
            elif self.fill_method == 'bfill':
                df['value'] = df['value'].fillna(method='bfill')
            else:
                df['value'] = df['value'].interpolate()
        
        return df
    
    def resample(self, df: pd.DataFrame, metric_col: str = 'value') -> pd.DataFrame:
        """Resample to consistent intervals"""
        df = df.copy()
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df = df.set_index('timestamp')
        
        resampled = df.resample(self.resample_interval).agg({
            metric_col: 'mean'
        }).reset_index()
        
        logger.info(f"Resampled from {len(df)} to {len(resampled)} records")
        return resampled
    
    def remove_outliers(self, df: pd.DataFrame, column: str = 'value') -> pd.DataFrame:
        """Remove outliers using specified method"""
        df = df.copy()
        
        if self.outlier_method == 'iqr':
            Q1 = df[column].quantile(0.25)
            Q3 = df[column].quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - self.outlier_threshold * IQR
            upper_bound = Q3 + self.outlier_threshold * IQR
            mask = (df[column] >= lower_bound) & (df[column] <= upper_bound)
        
        elif self.outlier_method == 'zscore':
            z_scores = np.abs((df[column] - df[column].mean()) / df[column].std())
            mask = z_scores < self.outlier_threshold
        
        else:
            return df
        
        outlier_count = (~mask).sum()
        logger.info(f"Removed {outlier_count} outliers")
        return df[mask].reset_index(drop=True)
    
    def preprocess(self, df: pd.DataFrame) -> pd.DataFrame:
        """Complete preprocessing pipeline"""
        df = self.clean(df)
        df = self.resample(df)
        df = self.remove_outliers(df)
        return df
