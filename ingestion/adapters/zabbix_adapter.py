"""
Zabbix Adapter - Collect metrics from Zabbix monitoring system
Supports both API and direct database access
"""

from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import pandas as pd
from loguru import logger

try:
    from pyzabbix import ZabbixAPI
    PYZABBIX_AVAILABLE = True
except ImportError:
    PYZABBIX_AVAILABLE = False
    logger.warning("pyzabbix not available, Zabbix adapter will have limited functionality")

from .base_adapter import BaseAdapter


class ZabbixAdapter(BaseAdapter):
    """
    Adapter for Zabbix monitoring system
    Collects network traffic, CPU, memory, and custom metrics
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize Zabbix adapter
        
        Args:
            config: Configuration with:
                - api_url: Zabbix API endpoint
                - username: Zabbix username
                - password: Zabbix password
                - hostname: Target host name (optional)
                - items: List of item keys to monitor
        """
        super().__init__(config)
        
        if not PYZABBIX_AVAILABLE:
            raise ImportError("pyzabbix package required for ZabbixAdapter")
        
        self.api_url = config.get('api_url', 'http://localhost/zabbix/api_jsonrpc.php')
        self.username = config.get('username', 'Admin')
        self.password = config.get('password', 'zabbix')
        self.hostname = config.get('hostname', 'Zabbix server')
        self.default_items = config.get('items', [
            'net.if.in[eth0]',
            'net.if.out[eth0]',
            'system.cpu.util',
            'vm.memory.size[available]'
        ])
        
        self.zapi = None
        self.host_id = None
    
    def connect(self) -> bool:
        """
        Connect to Zabbix API and authenticate
        
        Returns:
            bool: True if successful
        """
        try:
            self.zapi = ZabbixAPI(self.api_url)
            self.zapi.login(self.username, self.password)
            
            # Get host ID
            hosts = self.zapi.host.get(filter={'host': self.hostname})
            if not hosts:
                logger.error(f"Host '{self.hostname}' not found in Zabbix")
                return False
            
            self.host_id = hosts[0]['hostid']
            logger.info(f"Connected to Zabbix API, host_id: {self.host_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to connect to Zabbix: {e}")
            return False
    
    def fetch_data(
        self,
        metrics: Optional[List[str]] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        **kwargs
    ) -> pd.DataFrame:
        """
        Fetch historical data from Zabbix
        
        Args:
            metrics: List of Zabbix item keys (e.g., 'net.if.in[eth0]')
            start_time: Start timestamp
            end_time: End timestamp
        
        Returns:
            DataFrame with columns: timestamp, metric_name, value, source
        """
        if metrics is None:
            metrics = self.default_items
        
        if start_time is None:
            start_time = datetime.now() - timedelta(days=1)
        
        if end_time is None:
            end_time = datetime.now()
        
        # Convert to Unix timestamps
        time_from = int(start_time.timestamp())
        time_till = int(end_time.timestamp())
        
        all_data = []
        
        for item_key in metrics:
            try:
                # Get item ID
                items = self.zapi.item.get(
                    hostids=self.host_id,
                    search={'key_': item_key},
                    output=['itemid', 'name', 'key_', 'units']
                )
                
                if not items:
                    logger.warning(f"Item '{item_key}' not found for host {self.hostname}")
                    continue
                
                item = items[0]
                item_id = item['itemid']
                item_name = item.get('name', item_key)
                
                # Get historical data
                history = self.zapi.history.get(
                    itemids=item_id,
                    time_from=time_from,
                    time_till=time_till,
                    sortfield='clock',
                    sortorder='ASC',
                    output='extend'
                )
                
                # Convert to DataFrame format
                for record in history:
                    all_data.append({
                        'timestamp': datetime.fromtimestamp(int(record['clock'])),
                        'metric_name': item_key,
                        'value': float(record['value']),
                        'source': 'zabbix',
                        'metadata': {
                            'item_id': item_id,
                            'item_name': item_name,
                            'host': self.hostname,
                            'units': item.get('units', '')
                        }
                    })
                
                logger.debug(f"Fetched {len(history)} records for {item_key}")
                
            except Exception as e:
                logger.error(f"Error fetching data for {item_key}: {e}")
                continue
        
        if not all_data:
            logger.warning("No data fetched from Zabbix")
            return pd.DataFrame(columns=['timestamp', 'metric_name', 'value', 'source'])
        
        df = pd.DataFrame(all_data)
        logger.info(f"Fetched total {len(df)} records from Zabbix")
        return df
    
    def get_available_metrics(self) -> List[str]:
        """
        Get all available item keys for the host
        
        Returns:
            List of item keys
        """
        try:
            items = self.zapi.item.get(
                hostids=self.host_id,
                output=['key_', 'name'],
                monitored=True
            )
            
            metrics = [item['key_'] for item in items]
            logger.info(f"Found {len(metrics)} available metrics in Zabbix")
            return metrics
            
        except Exception as e:
            logger.error(f"Error getting available metrics: {e}")
            return []
    
    def get_latest_values(self, metrics: Optional[List[str]] = None) -> Dict[str, float]:
        """
        Get latest values for specified metrics
        
        Args:
            metrics: List of item keys
        
        Returns:
            Dictionary mapping metric names to latest values
        """
        if metrics is None:
            metrics = self.default_items
        
        latest_values = {}
        
        for item_key in metrics:
            try:
                items = self.zapi.item.get(
                    hostids=self.host_id,
                    search={'key_': item_key},
                    output=['itemid', 'lastvalue', 'lastclock']
                )
                
                if items:
                    latest_values[item_key] = float(items[0].get('lastvalue', 0))
                
            except Exception as e:
                logger.error(f"Error getting latest value for {item_key}: {e}")
                continue
        
        return latest_values
    
    def disconnect(self) -> None:
        """Close Zabbix API connection"""
        if self.zapi:
            try:
                self.zapi.user.logout()
                logger.info("Logged out from Zabbix API")
            except Exception as e:
                logger.warning(f"Error during Zabbix logout: {e}")
        
        super().disconnect()
