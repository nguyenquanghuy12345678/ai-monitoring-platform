"""
Base Adapter - Abstract interface for all data source adapters
Ensures consistent data format across different sources
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from datetime import datetime
import pandas as pd
from loguru import logger


class BaseAdapter(ABC):
    """
    Abstract base class for data source adapters
    All adapters must implement these methods to ensure compatibility
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize adapter with configuration
        
        Args:
            config: Configuration dictionary for the adapter
        """
        self.config = config
        self.source_name = self.__class__.__name__.replace('Adapter', '').lower()
        logger.info(f"Initialized {self.source_name} adapter")
    
    @abstractmethod
    def connect(self) -> bool:
        """
        Establish connection to data source
        
        Returns:
            bool: True if connection successful, False otherwise
        """
        pass
    
    @abstractmethod
    def fetch_data(
        self,
        metrics: List[str],
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        **kwargs
    ) -> pd.DataFrame:
        """
        Fetch data from source
        
        Args:
            metrics: List of metric names to fetch
            start_time: Start timestamp (optional)
            end_time: End timestamp (optional)
            **kwargs: Additional source-specific parameters
        
        Returns:
            DataFrame with standardized format:
                - timestamp: datetime
                - metric_name: str
                - value: float
                - source: str
                - metadata: dict (optional)
        """
        pass
    
    @abstractmethod
    def get_available_metrics(self) -> List[str]:
        """
        Get list of available metrics from source
        
        Returns:
            List of metric names
        """
        pass
    
    def disconnect(self) -> None:
        """
        Close connection to data source
        Override if cleanup is needed
        """
        logger.info(f"Disconnected from {self.source_name}")
    
    def validate_data(self, df: pd.DataFrame) -> bool:
        """
        Validate that DataFrame matches expected format
        
        Args:
            df: DataFrame to validate
        
        Returns:
            bool: True if valid, False otherwise
        """
        required_columns = ['timestamp', 'metric_name', 'value', 'source']
        
        if df.empty:
            logger.warning(f"Empty DataFrame from {self.source_name}")
            return False
        
        missing_columns = set(required_columns) - set(df.columns)
        if missing_columns:
            logger.error(f"Missing required columns: {missing_columns}")
            return False
        
        # Validate data types
        if not pd.api.types.is_datetime64_any_dtype(df['timestamp']):
            logger.error("timestamp column must be datetime type")
            return False
        
        if not pd.api.types.is_numeric_dtype(df['value']):
            logger.error("value column must be numeric type")
            return False
        
        logger.debug(f"Data validation passed for {self.source_name}")
        return True
    
    def normalize_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Normalize data to standard format
        
        Args:
            df: Raw DataFrame
        
        Returns:
            Normalized DataFrame
        """
        df = df.copy()
        
        # Ensure timestamp is datetime
        if not pd.api.types.is_datetime64_any_dtype(df['timestamp']):
            df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        # Sort by timestamp
        df = df.sort_values('timestamp').reset_index(drop=True)
        
        # Add source if not present
        if 'source' not in df.columns:
            df['source'] = self.source_name
        
        # Remove duplicates
        df = df.drop_duplicates(subset=['timestamp', 'metric_name'], keep='last')
        
        logger.debug(f"Normalized {len(df)} records from {self.source_name}")
        return df
    
    def get_data(
        self,
        metrics: List[str],
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        **kwargs
    ) -> pd.DataFrame:
        """
        High-level method to fetch and normalize data
        
        Args:
            metrics: List of metric names
            start_time: Start timestamp
            end_time: End timestamp
            **kwargs: Additional parameters
        
        Returns:
            Normalized DataFrame
        """
        try:
            # Connect to source
            if not self.connect():
                raise ConnectionError(f"Failed to connect to {self.source_name}")
            
            # Fetch data
            df = self.fetch_data(metrics, start_time, end_time, **kwargs)
            
            # Normalize and validate
            df = self.normalize_data(df)
            
            if not self.validate_data(df):
                raise ValueError("Data validation failed")
            
            logger.info(f"Successfully fetched {len(df)} records from {self.source_name}")
            return df
            
        except Exception as e:
            logger.error(f"Error fetching data from {self.source_name}: {e}")
            raise
        
        finally:
            self.disconnect()
