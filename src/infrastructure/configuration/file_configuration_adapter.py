#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Configuration Adapter

Concrete implementation of ConfigurationPort that reads from configuration files.
This adapter handles ALL file-based configuration access.

SEPARATION OF CONCERNS:
- This adapter handles ALL configuration file reading
- Business logic has NO knowledge of file formats or locations
- Configuration validation and type conversion handled here
"""

import logging
from typing import Any, Dict, List, Optional, Union
from decimal import Decimal
from pathlib import Path
import yaml
import json

from src.application.ports.configuration_port import (
    ConfigurationPort, ConfigurationError, ConfigurationValidationError
)

logger = logging.getLogger(__name__)


class FileConfigurationAdapter(ConfigurationPort):
    """
    File configuration adapter.
    
    Reads configuration from YAML or JSON files and provides
    type-safe access with validation and defaults.
    """
    
    def __init__(self, config_file_path: Union[str, Path], file_format: str = "yaml"):
        """
        Initialize file configuration adapter.
        
        Args:
            config_file_path: Path to configuration file
            file_format: File format ("yaml" or "json")
        """
        self.config_file_path = Path(config_file_path)
        self.file_format = file_format.lower()
        self._config_data: Dict[str, Any] = {}
        
        if self.file_format not in ["yaml", "json"]:
            raise ConfigurationError(f"Unsupported file format: {file_format}")
        
        self._load_configuration()
        
        logger.info(f"File configuration adapter initialized from: {self.config_file_path}")
    
    def _load_configuration(self) -> None:
        """Load configuration from file."""
        try:
            if not self.config_file_path.exists():
                logger.warning(f"Configuration file not found: {self.config_file_path}")
                self._config_data = {}
                return
            
            with open(self.config_file_path, 'r', encoding='utf-8') as f:
                if self.file_format == "yaml":
                    self._config_data = yaml.safe_load(f) or {}
                elif self.file_format == "json":
                    self._config_data = json.load(f) or {}
            
            logger.info(f"Loaded configuration from {self.config_file_path}")
            
        except Exception as e:
            logger.error(f"Failed to load configuration from {self.config_file_path}: {e}")
            raise ConfigurationError(f"Failed to load configuration file: {e}")
    
    def _get_nested_value(self, key_path: str, default: Any = None) -> Any:
        """
        Get value from nested configuration using dot notation.
        
        Args:
            key_path: Dot-separated key path (e.g., "database.host")
            default: Default value if key not found
            
        Returns:
            Configuration value or default
        """
        keys = key_path.split('.')
        value = self._config_data
        
        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return default
        
        return value
    
    def get_database_config(self) -> Dict[str, Any]:
        """Get database configuration from file."""
        db_config = self._get_nested_value('database', {})
        
        return {
            'host': db_config.get('host', 'localhost'),
            'port': db_config.get('port', 5432),
            'database': db_config.get('database', 'trading'),
            'username': db_config.get('username', 'trader'),
            'password': db_config.get('password', ''),
            'path': db_config.get('path', 'data/trading.db'),
            'max_connections': db_config.get('max_connections', 10),
            'connection_timeout': db_config.get('connection_timeout', 30)
        }
    
    def get_market_data_config(self) -> Dict[str, Any]:
        """Get market data configuration from file."""
        market_config = self._get_nested_value('market_data', {})
        
        return {
            'data_directory': market_config.get('data_directory', 'data'),
            'symbols_file': market_config.get('symbols_file', None),
            'auto_load': market_config.get('auto_load', True),
            'refresh_interval': market_config.get('refresh_interval', 300),
            'api_key': market_config.get('api_key', None),
            'api_url': market_config.get('api_url', None),
            'timeout': market_config.get('timeout', 30)
        }
    
    def get_risk_config(self) -> Dict[str, Any]:
        """Get risk management configuration from file."""
        risk_config = self._get_nested_value('risk', {})
        
        return {
            'max_position_size': Decimal(str(risk_config.get('max_position_size', '10000.0'))),
            'risk_per_trade': Decimal(str(risk_config.get('risk_per_trade', '0.02'))),
            'daily_loss_limit': Decimal(str(risk_config.get('daily_loss_limit', '5000.0'))),
            'total_loss_limit': Decimal(str(risk_config.get('total_loss_limit', '25000.0'))),
            'max_positions': risk_config.get('max_positions', 10),
            'max_leverage': Decimal(str(risk_config.get('max_leverage', '1.0'))),
            'stop_loss_percentage': Decimal(str(risk_config.get('stop_loss_percentage', '0.05')))
        }
    
    def get_broker_config(self) -> Dict[str, Any]:
        """Get broker configuration from file."""
        broker_config = self._get_nested_value('broker', {})
        
        return {
            'broker_type': broker_config.get('broker_type', 'simulated'),
            'api_key': broker_config.get('api_key', None),
            'api_secret': broker_config.get('api_secret', None),
            'host': broker_config.get('host', 'localhost'),
            'port': broker_config.get('port', 7497),
            'client_id': broker_config.get('client_id', 1),
            'connection_timeout': broker_config.get('connection_timeout', 30),
            'commission_per_trade': Decimal(str(broker_config.get('commission_per_trade', '10.0'))),
            'slippage_per_trade': Decimal(str(broker_config.get('slippage_per_trade', '0.001')))
        }
    
    def get_trading_config(self) -> Dict[str, Any]:
        """Get trading configuration from file."""
        trading_config = self._get_nested_value('trading', {})
        
        return {
            'mode': trading_config.get('mode', 'paper'),
            'symbols': trading_config.get('symbols', []),
            'market_start': trading_config.get('market_start', '09:15'),
            'market_end': trading_config.get('market_end', '15:30'),
            'timezone': trading_config.get('timezone', 'Asia/Kolkata'),
            'initial_capital': Decimal(str(trading_config.get('initial_capital', '100000.0'))),
            'enable_short_selling': trading_config.get('enable_short_selling', False)
        }
    
    def get_monitoring_config(self) -> Dict[str, Any]:
        """Get monitoring and logging configuration from file."""
        monitoring_config = self._get_nested_value('monitoring', {})
        
        return {
            'log_level': monitoring_config.get('log_level', 'INFO'),
            'log_file': monitoring_config.get('log_file', None),
            'enable_metrics': monitoring_config.get('enable_metrics', True),
            'metrics_port': monitoring_config.get('metrics_port', 8000),
            'enable_dashboard': monitoring_config.get('enable_dashboard', True),
            'dashboard_port': monitoring_config.get('dashboard_port', 8501),
            'enable_file_logging': monitoring_config.get('enable_file_logging', True),
            'log_rotation_size': monitoring_config.get('log_rotation_size', 10485760)
        }
    
    def get_notification_config(self) -> Dict[str, Any]:
        """Get notification configuration from file."""
        notification_config = self._get_nested_value('notifications', {})
        
        return {
            'email_enabled': notification_config.get('email_enabled', False),
            'email_recipients': notification_config.get('email_recipients', []),
            'email_smtp_host': notification_config.get('email_smtp_host', None),
            'email_smtp_port': notification_config.get('email_smtp_port', 587),
            'email_username': notification_config.get('email_username', None),
            'email_password': notification_config.get('email_password', None),
            'sms_enabled': notification_config.get('sms_enabled', False),
            'sms_recipients': notification_config.get('sms_recipients', []),
            'webhook_enabled': notification_config.get('webhook_enabled', False),
            'webhook_urls': notification_config.get('webhook_urls', [])
        }
    
    def get_string(self, key: str, default: Optional[str] = None) -> str:
        """Get string configuration value from file."""
        value = self._get_nested_value(key, default)
        
        if value is None:
            raise ConfigurationError(f"Required configuration key '{key}' not found", key)
        
        return str(value)
    
    def get_int(self, key: str, default: Optional[int] = None) -> int:
        """Get integer configuration value from file."""
        value = self._get_nested_value(key, default)
        
        if value is None:
            raise ConfigurationError(f"Required configuration key '{key}' not found", key)
        
        try:
            return int(value)
        except (ValueError, TypeError) as e:
            raise ConfigurationValidationError(
                f"Configuration key '{key}' must be an integer, got: {value}", key, value
            ) from e
    
    def get_float(self, key: str, default: Optional[float] = None) -> float:
        """Get float configuration value from file."""
        value = self._get_nested_value(key, default)
        
        if value is None:
            raise ConfigurationError(f"Required configuration key '{key}' not found", key)
        
        try:
            return float(value)
        except (ValueError, TypeError) as e:
            raise ConfigurationValidationError(
                f"Configuration key '{key}' must be a float, got: {value}", key, value
            ) from e
    
    def get_decimal(self, key: str, default: Optional[Decimal] = None) -> Decimal:
        """Get decimal configuration value from file."""
        value = self._get_nested_value(key, default)
        
        if value is None:
            raise ConfigurationError(f"Required configuration key '{key}' not found", key)
        
        try:
            return Decimal(str(value))
        except (ValueError, TypeError) as e:
            raise ConfigurationValidationError(
                f"Configuration key '{key}' must be a decimal, got: {value}", key, value
            ) from e
    
    def get_bool(self, key: str, default: Optional[bool] = None) -> bool:
        """Get boolean configuration value from file."""
        value = self._get_nested_value(key, default)
        
        if value is None:
            raise ConfigurationError(f"Required configuration key '{key}' not found", key)
        
        if isinstance(value, bool):
            return value
        
        if isinstance(value, str):
            value_lower = value.lower()
            if value_lower in ('true', '1', 'yes', 'on', 'enabled'):
                return True
            elif value_lower in ('false', '0', 'no', 'off', 'disabled'):
                return False
        
        raise ConfigurationValidationError(
            f"Configuration key '{key}' must be a boolean, got: {value}", key, value
        )
    
    def get_list(self, key: str, default: Optional[List[str]] = None) -> List[str]:
        """Get list configuration value from file."""
        value = self._get_nested_value(key, default)
        
        if value is None:
            raise ConfigurationError(f"Required configuration key '{key}' not found", key)
        
        if isinstance(value, list):
            return [str(item) for item in value]
        
        if isinstance(value, str):
            # Split by comma if it's a string
            return [item.strip() for item in value.split(',') if item.strip()]
        
        raise ConfigurationValidationError(
            f"Configuration key '{key}' must be a list, got: {value}", key, value
        )
    
    def get_dict(self, key: str, default: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Get dictionary configuration value from file."""
        value = self._get_nested_value(key, default)
        
        if value is None:
            raise ConfigurationError(f"Required configuration key '{key}' not found", key)
        
        if isinstance(value, dict):
            return value
        
        raise ConfigurationValidationError(
            f"Configuration key '{key}' must be a dictionary, got: {value}", key, value
        )
    
    def has_key(self, key: str) -> bool:
        """Check if configuration key exists in file."""
        return self._get_nested_value(key) is not None
    
    def get_all_keys(self) -> List[str]:
        """Get all available configuration keys."""
        def _get_keys(data: Dict[str, Any], prefix: str = "") -> List[str]:
            keys = []
            for key, value in data.items():
                full_key = f"{prefix}.{key}" if prefix else key
                keys.append(full_key)
                
                if isinstance(value, dict):
                    keys.extend(_get_keys(value, full_key))
            
            return keys
        
        return sorted(_get_keys(self._config_data))
    
    def validate_configuration(self) -> Dict[str, List[str]]:
        """Validate all configuration values."""
        errors: Dict[str, List[str]] = {}
        
        try:
            # Validate database config
            db_errors = []
            db_config = self.get_database_config()
            
            if db_config['port'] < 1 or db_config['port'] > 65535:
                db_errors.append("Database port must be between 1 and 65535")
            
            if db_config['max_connections'] < 1:
                db_errors.append("Database max_connections must be positive")
            
            if db_errors:
                errors['database'] = db_errors
                
        except Exception as e:
            errors['database'] = [f"Database configuration error: {e}"]
        
        try:
            # Validate risk config
            risk_errors = []
            risk_config = self.get_risk_config()
            
            if risk_config['risk_per_trade'] <= 0 or risk_config['risk_per_trade'] >= 1:
                risk_errors.append("Risk per trade must be between 0 and 1")
            
            if risk_config['max_position_size'] <= 0:
                risk_errors.append("Max position size must be positive")
            
            if risk_config['max_positions'] < 1:
                risk_errors.append("Max positions must be at least 1")
            
            if risk_errors:
                errors['risk'] = risk_errors
                
        except Exception as e:
            errors['risk'] = [f"Risk configuration error: {e}"]
        
        try:
            # Validate trading config
            trading_errors = []
            trading_config = self.get_trading_config()
            
            if trading_config['mode'] not in ['paper', 'live']:
                trading_errors.append("Trading mode must be 'paper' or 'live'")
            
            if trading_config['initial_capital'] <= 0:
                trading_errors.append("Initial capital must be positive")
            
            if trading_errors:
                errors['trading'] = trading_errors
                
        except Exception as e:
            errors['trading'] = [f"Trading configuration error: {e}"]
        
        return errors
    
    def reload_configuration(self) -> None:
        """Reload configuration from file."""
        self._load_configuration()
        logger.info(f"Configuration reloaded from {self.config_file_path}")
    
    def save_configuration(self, config_data: Dict[str, Any]) -> None:
        """Save configuration to file."""
        try:
            self.config_file_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(self.config_file_path, 'w', encoding='utf-8') as f:
                if self.file_format == "yaml":
                    yaml.safe_dump(config_data, f, default_flow_style=False, indent=2)
                elif self.file_format == "json":
                    json.dump(config_data, f, indent=2, ensure_ascii=False)
            
            self._config_data = config_data
            logger.info(f"Configuration saved to {self.config_file_path}")
            
        except Exception as e:
            logger.error(f"Failed to save configuration to {self.config_file_path}: {e}")
            raise ConfigurationError(f"Failed to save configuration file: {e}")
    
    def get_configuration_summary(self) -> Dict[str, Any]:
        """Get a summary of current configuration (without sensitive values)."""
        summary = {}
        
        # Database config (without password)
        db_config = self.get_database_config()
        summary['database'] = {k: v for k, v in db_config.items() if k != 'password'}
        
        # Market data config (without API keys)
        market_config = self.get_market_data_config()
        summary['market_data'] = {k: v for k, v in market_config.items() if 'api_key' not in k}
        
        # Risk config
        summary['risk'] = self.get_risk_config()
        
        # Broker config (without secrets)
        broker_config = self.get_broker_config()
        summary['broker'] = {k: v for k, v in broker_config.items() 
                           if not any(secret in k for secret in ['api_key', 'api_secret', 'password'])}
        
        # Trading config
        summary['trading'] = self.get_trading_config()
        
        # Monitoring config
        summary['monitoring'] = self.get_monitoring_config()
        
        # Notification config (without credentials)
        notification_config = self.get_notification_config()
        summary['notifications'] = {k: v for k, v in notification_config.items() 
                                  if not any(secret in k for secret in ['password', 'api_key', 'token'])}
        
        return summary