"""
Prometheus Adapter - Collect metrics from Prometheus monitoring system
Supports PromQL queries and time-range queries
"""

from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import pandas as pd
from loguru import logger
import requests
from urllib.parse import urljoin

from .base_adapter import BaseAdapter


class PrometheusAdapter(BaseAdapter):
    """
    Adapter for Prometheus monitoring system
    Executes PromQL queries and converts results to standard format
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize Prometheus adapter
        
        Args:
            config: Configuration with:
                - url: Prometheus server URL
                - queries: Dict of metric_name -> PromQL query
                - timeout: Request timeout in seconds
        """
        super().__init__(config)
        
        self.url = config.get('url', 'http://localhost:9090')
        self.api_url = urljoin(self.url, '/api/v1/')
        self.timeout = config.get('timeout', 30)
        self.default_queries = config.get('queries', {
            'http_request_rate': 'rate(http_requests_total[5m])',
            'cpu_usage': 'rate(node_cpu_seconds_total{mode="user"}[5m])',
            'memory_available': 'node_memory_MemAvailable_bytes',
            'disk_io': 'rate(node_disk_io_time_seconds_total[5m])'
        })
        
        self.session = None
    
    def connect(self) -> bool:
        """
        Test connection to Prometheus
        
        Returns:
            bool: True if successful
        """
        try:
            self.session = requests.Session()
            
            # Test connection
            response = self.session.get(
                urljoin(self.api_url, 'query'),
                params={'query': '1'},
                timeout=self.timeout
            )
            response.raise_for_status()
            
            logger.info(f"Connected to Prometheus at {self.url}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to connect to Prometheus: {e}")
            return False
    
    def fetch_data(
        self,
        metrics: Optional[List[str]] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        **kwargs
    ) -> pd.DataFrame:
        """
        Fetch data from Prometheus using range queries
        
        Args:
            metrics: List of metric names (keys in queries dict)
            start_time: Start timestamp
            end_time: End timestamp
            **kwargs: Additional parameters like 'step' (query resolution)
        
        Returns:
            DataFrame with columns: timestamp, metric_name, value, source
        """
        if metrics is None:
            metrics = list(self.default_queries.keys())
        
        if start_time is None:
            start_time = datetime.now() - timedelta(hours=1)
        
        if end_time is None:
            end_time = datetime.now()
        
        step = kwargs.get('step', '5m')  # Default 5 minute resolution
        
        all_data = []
        
        for metric_name in metrics:
            # Get PromQL query
            if metric_name in self.default_queries:
                query = self.default_queries[metric_name]
            else:
                # Treat metric_name as direct PromQL query
                query = metric_name
            
            try:
                # Execute range query
                params = {
                    'query': query,
                    'start': start_time.isoformat(),
                    'end': end_time.isoformat(),
                    'step': step
                }
                
                response = self.session.get(
                    urljoin(self.api_url, 'query_range'),
                    params=params,
                    timeout=self.timeout
                )
                response.raise_for_status()
                
                result = response.json()
                
                if result['status'] != 'success':
                    logger.error(f"Prometheus query failed: {result.get('error', 'Unknown error')}")
                    continue
                
                # Parse results
                for series in result['data']['result']:
                    metric_labels = series.get('metric', {})
                    values = series.get('values', [])
                    
                    for timestamp, value in values:
                        all_data.append({
                            'timestamp': datetime.fromtimestamp(float(timestamp)),
                            'metric_name': metric_name,
                            'value': float(value),
                            'source': 'prometheus',
                            'metadata': {
                                'query': query,
                                'labels': metric_labels
                            }
                        })
                
                logger.debug(f"Fetched {len(values)} records for {metric_name}")
                
            except Exception as e:
                logger.error(f"Error fetching data for {metric_name}: {e}")
                continue
        
        if not all_data:
            logger.warning("No data fetched from Prometheus")
            return pd.DataFrame(columns=['timestamp', 'metric_name', 'value', 'source'])
        
        df = pd.DataFrame(all_data)
        logger.info(f"Fetched total {len(df)} records from Prometheus")
        return df
    
    def get_available_metrics(self) -> List[str]:
        """
        Get all available metric names from Prometheus
        
        Returns:
            List of metric names
        """
        try:
            response = self.session.get(
                urljoin(self.api_url, 'label/__name__/values'),
                timeout=self.timeout
            )
            response.raise_for_status()
            
            result = response.json()
            
            if result['status'] == 'success':
                metrics = result['data']
                logger.info(f"Found {len(metrics)} available metrics in Prometheus")
                return metrics
            
            return []
            
        except Exception as e:
            logger.error(f"Error getting available metrics: {e}")
            return []
    
    def query_instant(self, query: str) -> Dict[str, Any]:
        """
        Execute instant query (current value)
        
        Args:
            query: PromQL query
        
        Returns:
            Query result dictionary
        """
        try:
            response = self.session.get(
                urljoin(self.api_url, 'query'),
                params={'query': query},
                timeout=self.timeout
            )
            response.raise_for_status()
            
            return response.json()
            
        except Exception as e:
            logger.error(f"Error executing instant query: {e}")
            return {'status': 'error', 'error': str(e)}
    
    def get_latest_values(self, metrics: Optional[List[str]] = None) -> Dict[str, float]:
        """
        Get latest values for specified metrics
        
        Args:
            metrics: List of metric names
        
        Returns:
            Dictionary mapping metric names to latest values
        """
        if metrics is None:
            metrics = list(self.default_queries.keys())
        
        latest_values = {}
        
        for metric_name in metrics:
            query = self.default_queries.get(metric_name, metric_name)
            
            try:
                result = self.query_instant(query)
                
                if result['status'] == 'success' and result['data']['result']:
                    # Get first result value
                    value = float(result['data']['result'][0]['value'][1])
                    latest_values[metric_name] = value
                
            except Exception as e:
                logger.error(f"Error getting latest value for {metric_name}: {e}")
                continue
        
        return latest_values
    
    def disconnect(self) -> None:
        """Close session"""
        if self.session:
            self.session.close()
        
        super().disconnect()
