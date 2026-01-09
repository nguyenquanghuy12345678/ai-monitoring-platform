"""
Application Log Adapter - Parse and extract metrics from application logs
Supports JSON, syslog, and custom log formats
"""

from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import pandas as pd
from loguru import logger
import json
import re
from pathlib import Path

from .base_adapter import BaseAdapter


class AppLogAdapter(BaseAdapter):
    """
    Adapter for application logs
    Extracts metrics like response time, error rate, request count from logs
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize application log adapter
        
        Args:
            config: Configuration with:
                - log_paths: List of log file paths
                - parse_format: 'json', 'syslog', or 'custom'
                - custom_regex: Regex pattern if format is 'custom'
                - metrics_config: Dict defining how to extract metrics
        """
        super().__init__(config)
        
        self.log_paths = config.get('log_paths', [])
        self.parse_format = config.get('parse_format', 'json')
        self.custom_regex = config.get('custom_regex', None)
        self.metrics_config = config.get('metrics_config', {
            'response_time': {
                'field': 'response_time',
                'type': 'numeric'
            },
            'request_count': {
                'type': 'count'
            },
            'error_rate': {
                'field': 'status',
                'type': 'conditional',
                'condition': lambda x: x >= 400
            }
        })
        
        self.log_files = []
    
    def connect(self) -> bool:
        """
        Verify log files exist and are readable
        
        Returns:
            bool: True if successful
        """
        try:
            self.log_files = []
            
            for log_path in self.log_paths:
                path = Path(log_path)
                
                if not path.exists():
                    logger.warning(f"Log file not found: {log_path}")
                    continue
                
                if not path.is_file():
                    logger.warning(f"Not a file: {log_path}")
                    continue
                
                self.log_files.append(path)
            
            if not self.log_files:
                logger.error("No valid log files found")
                return False
            
            logger.info(f"Found {len(self.log_files)} valid log files")
            return True
            
        except Exception as e:
            logger.error(f"Error accessing log files: {e}")
            return False
    
    def parse_log_line(self, line: str) -> Optional[Dict[str, Any]]:
        """
        Parse a single log line based on format
        
        Args:
            line: Log line string
        
        Returns:
            Parsed log entry dictionary or None if parsing fails
        """
        try:
            if self.parse_format == 'json':
                return json.loads(line.strip())
            
            elif self.parse_format == 'syslog':
                # Basic syslog format parsing
                # Example: Jan 1 10:00:00 hostname app[123]: message
                pattern = r'(\w+\s+\d+\s+\d+:\d+:\d+)\s+(\S+)\s+(\S+):\s+(.+)'
                match = re.match(pattern, line)
                
                if match:
                    timestamp_str, hostname, app, message = match.groups()
                    return {
                        'timestamp': timestamp_str,
                        'hostname': hostname,
                        'application': app,
                        'message': message
                    }
            
            elif self.parse_format == 'custom' and self.custom_regex:
                match = re.match(self.custom_regex, line)
                if match:
                    return match.groupdict()
            
            return None
            
        except Exception as e:
            logger.debug(f"Failed to parse log line: {e}")
            return None
    
    def extract_metrics_from_logs(
        self,
        start_time: datetime,
        end_time: datetime
    ) -> List[Dict[str, Any]]:
        """
        Extract metrics from log files
        
        Args:
            start_time: Start timestamp
            end_time: End timestamp
        
        Returns:
            List of metric dictionaries
        """
        all_metrics = []
        
        for log_file in self.log_files:
            try:
                with open(log_file, 'r', encoding='utf-8', errors='ignore') as f:
                    for line in f:
                        if not line.strip():
                            continue
                        
                        entry = self.parse_log_line(line)
                        if not entry:
                            continue
                        
                        # Parse timestamp
                        timestamp = self._parse_timestamp(entry)
                        if not timestamp:
                            continue
                        
                        # Filter by time range
                        if timestamp < start_time or timestamp > end_time:
                            continue
                        
                        # Extract configured metrics
                        for metric_name, metric_config in self.metrics_config.items():
                            metric_value = self._extract_metric_value(entry, metric_config)
                            
                            if metric_value is not None:
                                all_metrics.append({
                                    'timestamp': timestamp,
                                    'metric_name': metric_name,
                                    'value': metric_value,
                                    'source': 'app_log',
                                    'metadata': {
                                        'log_file': str(log_file),
                                        'entry': entry
                                    }
                                })
                
            except Exception as e:
                logger.error(f"Error reading log file {log_file}: {e}")
                continue
        
        return all_metrics
    
    def _parse_timestamp(self, entry: Dict[str, Any]) -> Optional[datetime]:
        """Parse timestamp from log entry"""
        timestamp_fields = ['timestamp', '@timestamp', 'time', 'datetime']
        
        for field in timestamp_fields:
            if field in entry:
                try:
                    ts_value = entry[field]
                    
                    if isinstance(ts_value, str):
                        # Try common timestamp formats
                        for fmt in [
                            '%Y-%m-%dT%H:%M:%S.%fZ',
                            '%Y-%m-%d %H:%M:%S',
                            '%d/%b/%Y:%H:%M:%S',
                        ]:
                            try:
                                return datetime.strptime(ts_value, fmt)
                            except ValueError:
                                continue
                        
                        # Try ISO format
                        return pd.to_datetime(ts_value)
                    
                    elif isinstance(ts_value, (int, float)):
                        return datetime.fromtimestamp(ts_value)
                
                except Exception as e:
                    logger.debug(f"Failed to parse timestamp from {field}: {e}")
                    continue
        
        return None
    
    def _extract_metric_value(
        self,
        entry: Dict[str, Any],
        metric_config: Dict[str, Any]
    ) -> Optional[float]:
        """Extract metric value based on configuration"""
        metric_type = metric_config.get('type', 'numeric')
        
        if metric_type == 'numeric':
            # Direct numeric field
            field = metric_config.get('field')
            if field and field in entry:
                try:
                    return float(entry[field])
                except (ValueError, TypeError):
                    return None
        
        elif metric_type == 'count':
            # Count occurrences
            return 1.0
        
        elif metric_type == 'conditional':
            # Conditional check
            field = metric_config.get('field')
            condition = metric_config.get('condition')
            
            if field and field in entry and condition:
                try:
                    if condition(entry[field]):
                        return 1.0
                    else:
                        return 0.0
                except Exception:
                    return None
        
        return None
    
    def fetch_data(
        self,
        metrics: Optional[List[str]] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        **kwargs
    ) -> pd.DataFrame:
        """
        Fetch and parse metrics from log files
        
        Args:
            metrics: List of metric names to extract (None = all configured)
            start_time: Start timestamp
            end_time: End timestamp
        
        Returns:
            DataFrame with columns: timestamp, metric_name, value, source
        """
        if start_time is None:
            start_time = datetime.now() - timedelta(hours=1)
        
        if end_time is None:
            end_time = datetime.now()
        
        # Filter metrics config if specific metrics requested
        if metrics:
            original_config = self.metrics_config
            self.metrics_config = {
                k: v for k, v in self.metrics_config.items() if k in metrics
            }
        
        try:
            # Extract metrics from logs
            all_metrics = self.extract_metrics_from_logs(start_time, end_time)
            
            if not all_metrics:
                logger.warning("No metrics extracted from logs")
                return pd.DataFrame(columns=['timestamp', 'metric_name', 'value', 'source'])
            
            df = pd.DataFrame(all_metrics)
            
            # Aggregate if needed (e.g., for count metrics)
            df = self._aggregate_metrics(df)
            
            logger.info(f"Extracted {len(df)} metric records from logs")
            return df
        
        finally:
            # Restore original config
            if metrics:
                self.metrics_config = original_config
    
    def _aggregate_metrics(self, df: pd.DataFrame, interval: str = '5min') -> pd.DataFrame:
        """
        Aggregate metrics over time intervals
        
        Args:
            df: Raw metrics DataFrame
            interval: Aggregation interval
        
        Returns:
            Aggregated DataFrame
        """
        if df.empty:
            return df
        
        # Group by metric and time interval
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df = df.set_index('timestamp')
        
        aggregated = df.groupby('metric_name').resample(interval).agg({
            'value': ['mean', 'sum', 'count']
        }).reset_index()
        
        # Flatten column names
        aggregated.columns = ['metric_name', 'timestamp', 'mean', 'sum', 'count']
        
        # Use appropriate aggregation based on metric type
        result = []
        for _, row in aggregated.iterrows():
            metric_config = self.metrics_config.get(row['metric_name'], {})
            metric_type = metric_config.get('type', 'numeric')
            
            if metric_type in ['count', 'conditional']:
                value = row['sum']
            else:
                value = row['mean']
            
            result.append({
                'timestamp': row['timestamp'],
                'metric_name': row['metric_name'],
                'value': value,
                'source': 'app_log'
            })
        
        return pd.DataFrame(result)
    
    def get_available_metrics(self) -> List[str]:
        """
        Get list of configured metrics
        
        Returns:
            List of metric names
        """
        return list(self.metrics_config.keys())
