#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Environment Configuration Adapter

Concrete implementation of ConfigurationPort that reads from environment variables.
This adapter handles ALL environment variable access.

SEPARATION OF CONCERNS:
- This adapter handles ALL environment variable reading
- Business logic has NO knowledge of environment variables
- Configuration validation and type conversion handled here
"""

import os
import logging
from typing import Any, Dict, List, Optional, Union
from decimal import Decimal
from pathlib import Path

from src.application.ports.configuration_port import (
    ConfigurationPort, ConfigurationError, ConfigurationValidationError
)

logger = logging.getLogger(__name__)


class EnvironmentConfigurationAdapter(ConfigurationPort):
    """
    Environment configuration adapter.
    
    Reads configuration from environment variables and provides
    type-safe access with validation and defaults.
    """
    
    def __init__(self, env_prefix: str = "TRADING_"):
        """
        Initialize environment configuration adapter.
        
        Args:
            env_prefix: Prefix for environment variables
        """
        self.env_prefix = env_prefix
        self._cache: Dict[str, Any] = {}
        self._load_configuration()
        
        logger.info(f"Environment configuration adapter initialized with prefix: {env_prefix}")
    
    def _load_configuration(self) -> None:
        """Load and cache configuration from environment variables."""
        try:
            # Load all environment variables with our prefix
            for key, value in os.environ.items():
                if key.startswith(self.env_prefix):
                    config_key = key[len(self.env_prefix):].lower()
                    self._cache[config_key] = value
            
            logger.info(f"Loaded {len(self._cache)} configuration values from environment")
            
        except Exception as e:
            logger.error(f"Failed to load environment configuration: {e}")
            raise ConfigurationError(f"Failed to load environment configuration: {e}")
    
    def get_database_config(self) -> Dict[str, Any]:
        """Get database configuration from environment variables."""
        return {
            'host': self.get_string('db_host', 'localhost'),
            'port': self.get_int('db_port', 5432),
            'database': self.get_string('db_name', 'trading'),
            'username': self.get_string('db_user', 'trader'),
            'password': self.get_string('db_password', ''),
            'path': self.get_string('db_path', 'data/trading.db'),
            'max_connections': self.get_int('db_max_connections', 10),
            'connection_timeout': self.get_int('db_connection_timeout', 30)
        }
    
    def get_market_data_config(self) -> Dict[str, Any]:
        """Get market data configuration from environment variables."""
        return {
            'data_directory': self.get_string('data_directory', 'data'),
            'symbols_file': self.get_string('symbols_file', None),
            'auto_load': self.get_bool('auto_load', True),
            'refresh_interval': self.get_int('refresh_interval', 300),
            'api_key': self.get_string('market_data_api_key', None),
            'api_url': self.get_string('market_data_api_url', None),
            'timeout': self.get_int('market_data_timeout', 30)
        }
    
    def get_risk_config(self) -> Dict[str, Any]:
        """Get risk management configuration from environment variables."""
        return {
            'max_position_size': self.get_decimal('max_position_size', Decimal('10000.0')),
            'risk_per_trade': self.get_decimal('risk_per_trade', Decimal('0.02')),
            'daily_loss_limit': self.get_decimal('daily_loss_limit', Decimal('5000.0')),
            'total_loss_limit': self.get_decimal('total_loss_limit', Decimal('25000.0')),
            'max_positions': self.get_int('max_positions', 10),
            'max_leverage': self.get_decimal('max_leverage', Decimal('1.0')),
            'stop_loss_percentage': self.get_decimal('stop_loss_percentage', Decimal('0.05'))
        }
    
    def get_broker_config(self) -> Dict[str, Any]:
        """Get broker configuration from environment variables."""
        return {
            'broker_type': self.get_string('broker_type', 'simulated'),
            'api_key': self.get_string('broker_api_key', None),
            'api_secret': self.get_string('broker_api_secret', None),
            'host': self.get_string('broker_host', 'localhost'),
            'port': self.get_int('broker_port', 7497),
            'client_id': self.get_int('broker_client_id', 1),
            'connection_timeout': self.get_int('broker_connection_timeout', 30),
            'commission_per_trade': self.get_decimal('commission_per_trade', Decimal('10.0')),
            'slippage_per_trade': self.get_decimal('slippage_per_trade', Decimal('0.001'))
        }
    
    def get_trading_config(self) -> Dict[str, Any]:
        """Get trading configuration from environment variables."""
        return {
            'mode': self.get_string('trading_mode', 'paper'),
            'symbols': self.get_list('trading_symbols', []),
            'market_start': self.get_string('market_start', '09:15'),
            'market_end': self.get_string('market_end', '15:30'),
            'timezone': self.get_string('market_timezone', 'Asia/Kolkata'),
            'initial_capital': self.get_decimal('initial_capital', Decimal('100000.0')),
            'enable_short_selling': self.get_bool('enable_short_selling', False)
        }
    
    def get_monitoring_config(self) -> Dict[str, Any]:
        """Get monitoring and logging configuration from environment variables."""
        return {
            'log_level': self.get_string('log_level', 'INFO'),
            'log_file': self.get_string('log_file', None),
            'enable_metrics': self.get_bool('enable_metrics', True),
            'metrics_port': self.get_int('metrics_port', 8000),
            'enable_dashboard': self.get_bool('enable_dashboard', True),
            'dashboard_port': self.get_int('dashboard_port', 8501),
            'enable_file_logging': self.get_bool('enable_file_logging', True),
            'log_rotation_size': self.get_int('log_rotation_size', 10485760)  # 10MB
        }
    
    def get_notification_config(self) -> Dict[str, Any]:
        """Get notification configuration from environment variables."""
        return {
            'email_enabled': self.get_bool('email_enabled', False),
            'email_recipients': self.get_list('email_recipients', []),
            'email_smtp_host': self.get_string('email_smtp_host', None),
            'email_smtp_port': self.get_int('email_smtp_port', 587),
            'email_username': self.get_string('email_username', None),
            'email_password': self.get_string('email_password', None),
            'sms_enabled': self.get_bool('sms_enabled', False),
            'sms_recipients': self.get_list('sms_recipients', []),
            'webhook_enabled': self.get_bool('webhook_enabled', False),
            'webhook_urls': self.get_list('webhook_urls', [])
        }
    
    def get_string(self, key: str, default: Optional[str] = None) -> Optional[str]:
        """Get string configuration value from environment."""
        env_key = f"{self.env_prefix}{key.upper()}"
        value = os.getenv(env_key, default)
        
        return value
    
    def get_int(self, key: str, default: Optional[int] = None) -> int:
        """Get integer configuration value from environment."""
        env_key = f"{self.env_prefix}{key.upper()}"
        value = os.getenv(env_key)
        
        if value is None:
            if default is None:
                raise ConfigurationError(f"Required configuration key '{key}' not found", key)
            return default
        
        try:
            return int(value)
        except ValueError as e:
            raise ConfigurationValidationError(
                f"Configuration key '{key}' must be an integer, got: {value}", key, value
            ) from e
    
    def get_float(self, key: str, default: Optional[float] = None) -> float:
        """Get float configuration value from environment."""
        env_key = f"{self.env_prefix}{key.upper()}"
        value = os.getenv(env_key)
        
        if value is None:
            if default is None:
                raise ConfigurationError(f"Required configuration key '{key}' not found", key)
            return default
        
        try:
            return float(value)
        except ValueError as e:
            raise ConfigurationValidationError(
                f"Configuration key '{key}' must be a float, got: {value}", key, value
            ) from e
    
    def get_decimal(self, key: str, default: Optional[Decimal] = None) -> Decimal:
        """Get decimal configuration value from environment."""
        env_key = f"{self.env_prefix}{key.upper()}"
        value = os.getenv(env_key)
        
        if value is None:
            if default is None:
                raise ConfigurationError(f"Required configuration key '{key}' not found", key)
            return default
        
        try:
            return Decimal(str(value))
        except (ValueError, TypeError) as e:
            raise ConfigurationValidationError(
                f"Configuration key '{key}' must be a decimal, got: {value}", key, value
            ) from e
    
    def get_bool(self, key: str, default: Optional[bool] = None) -> bool:
        """Get boolean configuration value from environment."""
        env_key = f"{self.env_prefix}{key.upper()}"
        value = os.getenv(env_key)
        
        if value is None:
            if default is None:
                raise ConfigurationError(f"Required configuration key '{key}' not found", key)
            return default
        
        # Handle various boolean representations
        if isinstance(value, str):
            value_lower = value.lower()
            if value_lower in ('true', '1', 'yes', 'on', 'enabled'):
                return True
            elif value_lower in ('false', '0', 'no', 'off', 'disabled'):
                return False
            else:
                raise ConfigurationValidationError(
                    f"Configuration key '{key}' must be a boolean, got: {value}", key, value
                )
        
        return bool(value)
    
    def get_list(self, key: str, default: Optional[List[str]] = None) -> List[str]:
        """Get list configuration value from environment."""
        env_key = f"{self.env_prefix}{key.upper()}"
        value = os.getenv(env_key)
        
        if value is None:
            if default is None:
                raise ConfigurationError(f"Required configuration key '{key}' not found", key)
            return default
        
        # Split by comma and strip whitespace
        if not value.strip():
            return []
        
        return [item.strip() for item in value.split(',') if item.strip()]
    
    def get_dict(self, key: str, default: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Get dictionary configuration value from environment."""
        env_key = f"{self.env_prefix}{key.upper()}"
        value = os.getenv(env_key)
        
        if value is None:
            if default is None:
                raise ConfigurationError(f"Required configuration key '{key}' not found", key)
            return default
        
        try:
            import json
            return json.loads(value)
        except json.JSONDecodeError as e:
            raise ConfigurationValidationError(
                f"Configuration key '{key}' must be valid JSON, got: {value}", key, value
            ) from e
    
    def has_key(self, key: str) -> bool:
        """Check if configuration key exists in environment."""
        env_key = f"{self.env_prefix}{key.upper()}"
        return env_key in os.environ
    
    def get_all_keys(self) -> List[str]:
        """Get all available configuration keys."""
        keys = []
        for env_key in os.environ.keys():
            if env_key.startswith(self.env_prefix):
                config_key = env_key[len(self.env_prefix):].lower()
                keys.append(config_key)
        return sorted(keys)
    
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
        
        try:
            # Validate monitoring config
            monitoring_errors = []
            monitoring_config = self.get_monitoring_config()
            
            valid_log_levels = ['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL']
            if monitoring_config['log_level'] not in valid_log_levels:
                monitoring_errors.append(f"Log level must be one of: {valid_log_levels}")
            
            if monitoring_config['metrics_port'] < 1 or monitoring_config['metrics_port'] > 65535:
                monitoring_errors.append("Metrics port must be between 1 and 65535")
            
            if monitoring_config['dashboard_port'] < 1 or monitoring_config['dashboard_port'] > 65535:
                monitoring_errors.append("Dashboard port must be between 1 and 65535")
            
            if monitoring_errors:
                errors['monitoring'] = monitoring_errors
                
        except Exception as e:
            errors['monitoring'] = [f"Monitoring configuration error: {e}"]
        
        return errors
    
    def reload_configuration(self) -> None:
        """Reload configuration from environment variables."""
        self._cache.clear()
        self._load_configuration()
        logger.info("Configuration reloaded from environment")
    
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