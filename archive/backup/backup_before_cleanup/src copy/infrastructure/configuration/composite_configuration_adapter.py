#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Composite Configuration Adapter

Combines multiple configuration sources with priority ordering.
This adapter allows layering configuration from multiple sources.

SEPARATION OF CONCERNS:
- This adapter handles configuration source composition
- Business logic doesn't know about multiple configuration sources
- Configuration priority and fallback logic handled here
"""

import logging
from typing import Any, Dict, List, Optional, Union
from decimal import Decimal

from src.application.ports.configuration_port import (
    ConfigurationPort, ConfigurationError, ConfigurationValidationError
)

logger = logging.getLogger(__name__)


class CompositeConfigurationAdapter(ConfigurationPort):
    """
    Composite configuration adapter.
    
    Combines multiple configuration sources with priority ordering.
    Higher priority sources override lower priority sources.
    """
    
    def __init__(self, adapters: List[ConfigurationPort], priority_order: Optional[List[str]] = None):
        """
        Initialize composite configuration adapter.
        
        Args:
            adapters: List of configuration adapters in priority order (first = highest priority)
            priority_order: Optional list of adapter names for logging/debugging
        """
        if not adapters:
            raise ConfigurationError("At least one configuration adapter must be provided")
        
        self.adapters = adapters
        self.priority_order = priority_order or [f"adapter_{i}" for i in range(len(adapters))]
        
        if len(self.priority_order) != len(adapters):
            raise ConfigurationError("Priority order length must match number of adapters")
        
        logger.info(f"Composite configuration adapter initialized with {len(adapters)} sources: {self.priority_order}")
    
    def _get_from_adapters(self, method_name: str, *args, **kwargs) -> Any:
        """
        Get value from adapters in priority order.
        
        Args:
            method_name: Name of method to call on adapters
            *args: Arguments to pass to method
            **kwargs: Keyword arguments to pass to method
            
        Returns:
            Value from first adapter that doesn't raise an exception
        """
        last_exception = None
        
        for i, adapter in enumerate(self.adapters):
            try:
                method = getattr(adapter, method_name)
                result = method(*args, **kwargs)
                
                # Log which adapter provided the value (for debugging)
                if logger.isEnabledFor(logging.DEBUG):
                    logger.debug(f"Configuration value from {self.priority_order[i]}: {method_name}")
                
                return result
                
            except (ConfigurationError, AttributeError) as e:
                last_exception = e
                continue
        
        # If no adapter could provide the value, raise the last exception
        if last_exception:
            raise last_exception
        else:
            raise ConfigurationError(f"No adapter could provide value for {method_name}")
    
    def _merge_configs(self, method_name: str) -> Dict[str, Any]:
        """
        Merge configuration dictionaries from all adapters.
        
        Args:
            method_name: Name of method to call on adapters
            
        Returns:
            Merged configuration dictionary
        """
        merged_config = {}
        
        # Start with lowest priority and work up (so higher priority overrides)
        for i in reversed(range(len(self.adapters))):
            adapter = self.adapters[i]
            try:
                method = getattr(adapter, method_name)
                config = method()
                
                if isinstance(config, dict):
                    # Merge dictionaries, with current config taking precedence
                    for key, value in config.items():
                        if key not in merged_config or value is not None:
                            merged_config[key] = value
                    
                    logger.debug(f"Merged config from {self.priority_order[i]}: {len(config)} keys")
                
            except (ConfigurationError, AttributeError):
                continue
        
        return merged_config
    
    def get_database_config(self) -> Dict[str, Any]:
        """Get database configuration from adapters."""
        return self._merge_configs('get_database_config')
    
    def get_market_data_config(self) -> Dict[str, Any]:
        """Get market data configuration from adapters."""
        return self._merge_configs('get_market_data_config')
    
    def get_risk_config(self) -> Dict[str, Any]:
        """Get risk management configuration from adapters."""
        return self._merge_configs('get_risk_config')
    
    def get_broker_config(self) -> Dict[str, Any]:
        """Get broker configuration from adapters."""
        return self._merge_configs('get_broker_config')
    
    def get_trading_config(self) -> Dict[str, Any]:
        """Get trading configuration from adapters."""
        return self._merge_configs('get_trading_config')
    
    def get_monitoring_config(self) -> Dict[str, Any]:
        """Get monitoring and logging configuration from adapters."""
        return self._merge_configs('get_monitoring_config')
    
    def get_notification_config(self) -> Dict[str, Any]:
        """Get notification configuration from adapters."""
        return self._merge_configs('get_notification_config')
    
    def get_string(self, key: str, default: Optional[str] = None) -> str:
        """Get string configuration value from adapters."""
        return self._get_from_adapters('get_string', key, default)
    
    def get_int(self, key: str, default: Optional[int] = None) -> int:
        """Get integer configuration value from adapters."""
        return self._get_from_adapters('get_int', key, default)
    
    def get_float(self, key: str, default: Optional[float] = None) -> float:
        """Get float configuration value from adapters."""
        return self._get_from_adapters('get_float', key, default)
    
    def get_decimal(self, key: str, default: Optional[Decimal] = None) -> Decimal:
        """Get decimal configuration value from adapters."""
        return self._get_from_adapters('get_decimal', key, default)
    
    def get_bool(self, key: str, default: Optional[bool] = None) -> bool:
        """Get boolean configuration value from adapters."""
        return self._get_from_adapters('get_bool', key, default)
    
    def get_list(self, key: str, default: Optional[List[str]] = None) -> List[str]:
        """Get list configuration value from adapters."""
        return self._get_from_adapters('get_list', key, default)
    
    def get_dict(self, key: str, default: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Get dictionary configuration value from adapters."""
        return self._get_from_adapters('get_dict', key, default)
    
    def has_key(self, key: str) -> bool:
        """Check if configuration key exists in any adapter."""
        for adapter in self.adapters:
            try:
                if adapter.has_key(key):
                    return True
            except (ConfigurationError, AttributeError):
                continue
        return False
    
    def get_all_keys(self) -> List[str]:
        """Get all available configuration keys from all adapters."""
        all_keys = set()
        
        for adapter in self.adapters:
            try:
                keys = adapter.get_all_keys()
                all_keys.update(keys)
            except (ConfigurationError, AttributeError):
                continue
        
        return sorted(list(all_keys))
    
    def validate_configuration(self) -> Dict[str, List[str]]:
        """Validate configuration from all adapters."""
        all_errors: Dict[str, List[str]] = {}
        
        for i, adapter in enumerate(self.adapters):
            try:
                adapter_errors = adapter.validate_configuration()
                
                # Prefix errors with adapter name for clarity
                for section, errors in adapter_errors.items():
                    section_key = f"{section} ({self.priority_order[i]})"
                    if section_key not in all_errors:
                        all_errors[section_key] = []
                    all_errors[section_key].extend(errors)
                    
            except (ConfigurationError, AttributeError) as e:
                adapter_key = f"adapter_errors ({self.priority_order[i]})"
                if adapter_key not in all_errors:
                    all_errors[adapter_key] = []
                all_errors[adapter_key].append(str(e))
        
        return all_errors
    
    def get_configuration_sources(self) -> List[Dict[str, Any]]:
        """Get information about all configuration sources."""
        sources = []
        
        for i, adapter in enumerate(self.adapters):
            source_info = {
                'name': self.priority_order[i],
                'type': type(adapter).__name__,
                'priority': i + 1  # 1 = highest priority
            }
            
            # Try to get additional info from adapter
            try:
                if hasattr(adapter, 'get_configuration_summary'):
                    source_info['summary'] = adapter.get_configuration_summary()
                elif hasattr(adapter, 'config_file_path'):
                    source_info['file_path'] = str(adapter.config_file_path)
                elif hasattr(adapter, 'env_prefix'):
                    source_info['env_prefix'] = adapter.env_prefix
            except Exception:
                pass  # Ignore errors getting additional info
            
            sources.append(source_info)
        
        return sources
    
    def reload_configuration(self) -> None:
        """Reload configuration from all adapters that support it."""
        reloaded_count = 0
        
        for i, adapter in enumerate(self.adapters):
            try:
                if hasattr(adapter, 'reload_configuration'):
                    adapter.reload_configuration()
                    reloaded_count += 1
                    logger.info(f"Reloaded configuration from {self.priority_order[i]}")
            except Exception as e:
                logger.warning(f"Failed to reload configuration from {self.priority_order[i]}: {e}")
        
        logger.info(f"Reloaded configuration from {reloaded_count}/{len(self.adapters)} sources")
    
    def get_effective_configuration(self) -> Dict[str, Any]:
        """Get the effective configuration after merging all sources."""
        effective_config = {}
        
        # Get all configuration sections
        config_methods = [
            'get_database_config',
            'get_market_data_config',
            'get_risk_config',
            'get_broker_config',
            'get_trading_config',
            'get_monitoring_config',
            'get_notification_config'
        ]
        
        for method_name in config_methods:
            section_name = method_name.replace('get_', '').replace('_config', '')
            try:
                effective_config[section_name] = self._merge_configs(method_name)
            except Exception as e:
                logger.warning(f"Failed to get {section_name} configuration: {e}")
                effective_config[section_name] = {}
        
        return effective_config
    
    def get_configuration_diagnostics(self) -> Dict[str, Any]:
        """Get detailed diagnostics about configuration sources and values."""
        diagnostics = {
            'sources': self.get_configuration_sources(),
            'effective_config': self.get_effective_configuration(),
            'validation_errors': self.validate_configuration(),
            'key_sources': {}  # Which source provides each key
        }
        
        # Determine which source provides each key
        all_keys = self.get_all_keys()
        for key in all_keys[:50]:  # Limit to first 50 keys to avoid too much output
            for i, adapter in enumerate(self.adapters):
                try:
                    if adapter.has_key(key):
                        diagnostics['key_sources'][key] = self.priority_order[i]
                        break
                except Exception:
                    continue
        
        return diagnostics