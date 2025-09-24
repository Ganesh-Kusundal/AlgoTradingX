#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Configuration Factory

Factory for creating configuration adapters based on environment or settings.
This factory handles the creation and composition of configuration sources.

SEPARATION OF CONCERNS:
- This factory handles configuration adapter creation
- Business logic doesn't know about specific configuration implementations
- Configuration sources can be combined and prioritized
"""

import logging
from typing import Optional, List, Dict, Any
from pathlib import Path
from enum import Enum

from src.application.ports.configuration_port import ConfigurationPort, ConfigurationError
from .environment_configuration_adapter import EnvironmentConfigurationAdapter
from .file_configuration_adapter import FileConfigurationAdapter
from .composite_configuration_adapter import CompositeConfigurationAdapter

logger = logging.getLogger(__name__)


class ConfigurationSource(str, Enum):
    """Configuration source types."""
    ENVIRONMENT = "environment"
    FILE = "file"
    COMPOSITE = "composite"


class ConfigurationFactory:
    """
    Factory for creating configuration adapters.
    
    Provides a centralized way to create and configure
    configuration adapters based on application needs.
    """
    
    @staticmethod
    def create_environment_configuration(env_prefix: str = "TRADING_") -> ConfigurationPort:
        """
        Create environment-based configuration adapter.
        
        Args:
            env_prefix: Prefix for environment variables
            
        Returns:
            Environment configuration adapter
        """
        logger.info(f"Creating environment configuration adapter with prefix: {env_prefix}")
        return EnvironmentConfigurationAdapter(env_prefix=env_prefix)
    
    @staticmethod
    def create_file_configuration(
        config_file_path: str,
        file_format: str = "yaml"
    ) -> ConfigurationPort:
        """
        Create file-based configuration adapter.
        
        Args:
            config_file_path: Path to configuration file
            file_format: File format ("yaml" or "json")
            
        Returns:
            File configuration adapter
        """
        logger.info(f"Creating file configuration adapter from: {config_file_path}")
        return FileConfigurationAdapter(config_file_path, file_format)
    
    @staticmethod
    def create_composite_configuration(
        adapters: List[ConfigurationPort],
        priority_order: Optional[List[str]] = None
    ) -> ConfigurationPort:
        """
        Create composite configuration adapter that combines multiple sources.
        
        Args:
            adapters: List of configuration adapters to combine
            priority_order: Order of priority for configuration sources
            
        Returns:
            Composite configuration adapter
        """
        logger.info(f"Creating composite configuration adapter with {len(adapters)} sources")
        return CompositeConfigurationAdapter(adapters, priority_order)
    
    @staticmethod
    def create_default_configuration(
        config_dir: Optional[str] = None,
        env_prefix: str = "TRADING_"
    ) -> ConfigurationPort:
        """
        Create default configuration adapter with standard setup.
        
        This creates a composite configuration that:
        1. First checks environment variables
        2. Then checks local config file
        3. Falls back to default config file
        
        Args:
            config_dir: Directory containing configuration files
            env_prefix: Prefix for environment variables
            
        Returns:
            Default configuration adapter
        """
        logger.info("Creating default configuration adapter")
        
        adapters = []
        
        # 1. Environment variables (highest priority)
        env_adapter = EnvironmentConfigurationAdapter(env_prefix=env_prefix)
        adapters.append(env_adapter)
        
        # 2. Local configuration file
        if config_dir:
            config_path = Path(config_dir)
        else:
            config_path = Path("config")
        
        local_config_file = config_path / "local.yaml"
        if local_config_file.exists():
            logger.info(f"Found local configuration file: {local_config_file}")
            local_adapter = FileConfigurationAdapter(local_config_file, "yaml")
            adapters.append(local_adapter)
        
        # 3. Default configuration file (lowest priority)
        default_config_file = config_path / "default.yaml"
        if default_config_file.exists():
            logger.info(f"Found default configuration file: {default_config_file}")
            default_adapter = FileConfigurationAdapter(default_config_file, "yaml")
            adapters.append(default_adapter)
        
        if len(adapters) == 1:
            return adapters[0]
        else:
            return CompositeConfigurationAdapter(
                adapters,
                priority_order=["environment", "local", "default"]
            )
    
    @staticmethod
    def create_configuration_from_env(
        config_source_env: str = "TRADING_CONFIG_SOURCE",
        config_file_env: str = "TRADING_CONFIG_FILE",
        env_prefix: str = "TRADING_"
    ) -> ConfigurationPort:
        """
        Create configuration adapter based on environment variable settings.
        
        Args:
            config_source_env: Environment variable specifying configuration source
            config_file_env: Environment variable specifying configuration file path
            env_prefix: Prefix for environment variables
            
        Returns:
            Configuration adapter based on environment settings
        """
        import os
        
        config_source = os.getenv(config_source_env, "default").lower()
        config_file = os.getenv(config_file_env)
        
        logger.info(f"Creating configuration from environment: source={config_source}")
        
        if config_source == "environment":
            return ConfigurationFactory.create_environment_configuration(env_prefix)
        
        elif config_source == "file":
            if not config_file:
                raise ConfigurationError(
                    f"Configuration file path must be specified in {config_file_env} "
                    f"when using file-based configuration"
                )
            
            file_format = "yaml" if config_file.endswith(('.yaml', '.yml')) else "json"
            return ConfigurationFactory.create_file_configuration(config_file, file_format)
        
        elif config_source == "composite" or config_source == "default":
            config_dir = os.path.dirname(config_file) if config_file else None
            return ConfigurationFactory.create_default_configuration(config_dir, env_prefix)
        
        else:
            raise ConfigurationError(f"Unknown configuration source: {config_source}")
    
    @staticmethod
    def validate_configuration_setup() -> Dict[str, Any]:
        """
        Validate the current configuration setup and return diagnostics.
        
        Returns:
            Dictionary with configuration diagnostics
        """
        import os
        
        diagnostics = {
            'environment_variables': {},
            'config_files': {},
            'recommendations': []
        }
        
        # Check environment variables
        env_vars = [key for key in os.environ.keys() if key.startswith('TRADING_')]
        diagnostics['environment_variables'] = {
            'count': len(env_vars),
            'variables': env_vars[:10]  # Show first 10
        }
        
        # Check configuration files
        config_dir = Path("config")
        config_files = []
        
        for config_file in ["default.yaml", "local.yaml", "production.yaml", "development.yaml"]:
            file_path = config_dir / config_file
            config_files.append({
                'file': config_file,
                'exists': file_path.exists(),
                'size': file_path.stat().st_size if file_path.exists() else 0
            })
        
        diagnostics['config_files'] = config_files
        
        # Provide recommendations
        if len(env_vars) == 0 and not any(f['exists'] for f in config_files):
            diagnostics['recommendations'].append(
                "No configuration found. Create a config/default.yaml file or set TRADING_* environment variables."
            )
        
        if len(env_vars) > 0 and any(f['exists'] for f in config_files):
            diagnostics['recommendations'].append(
                "Both environment variables and config files found. Environment variables will take precedence."
            )
        
        return diagnostics
    
    @staticmethod
    def create_test_configuration() -> ConfigurationPort:
        """
        Create configuration adapter for testing with safe defaults.
        
        Returns:
            Test configuration adapter
        """
        logger.info("Creating test configuration adapter")
        
        # Create a minimal in-memory configuration for testing
        test_config_data = {
            'database': {
                'host': 'localhost',
                'port': 5432,
                'database': 'test_trading',
                'username': 'test_user',
                'password': 'test_password',
                'path': ':memory:',
                'max_connections': 1,
                'connection_timeout': 5
            },
            'market_data': {
                'data_directory': 'test_data',
                'auto_load': False,
                'refresh_interval': 60,
                'timeout': 5
            },
            'risk': {
                'max_position_size': '1000.0',
                'risk_per_trade': '0.01',
                'daily_loss_limit': '100.0',
                'total_loss_limit': '500.0',
                'max_positions': 5,
                'max_leverage': '1.0',
                'stop_loss_percentage': '0.02'
            },
            'broker': {
                'broker_type': 'simulated',
                'host': 'localhost',
                'port': 7497,
                'client_id': 1,
                'connection_timeout': 5,
                'commission_per_trade': '1.0',
                'slippage_per_trade': '0.001'
            },
            'trading': {
                'mode': 'paper',
                'symbols': ['TEST'],
                'market_start': '09:00',
                'market_end': '16:00',
                'timezone': 'UTC',
                'initial_capital': '10000.0',
                'enable_short_selling': False
            },
            'monitoring': {
                'log_level': 'DEBUG',
                'enable_metrics': False,
                'metrics_port': 8000,
                'enable_dashboard': False,
                'dashboard_port': 8501,
                'enable_file_logging': False,
                'log_rotation_size': 1048576
            },
            'notifications': {
                'email_enabled': False,
                'email_recipients': [],
                'sms_enabled': False,
                'sms_recipients': [],
                'webhook_enabled': False,
                'webhook_urls': []
            }
        }
        
        # Create temporary file for test configuration
        import tempfile
        import yaml
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.safe_dump(test_config_data, f)
            temp_file_path = f.name
        
        return FileConfigurationAdapter(temp_file_path, "yaml")