#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Configuration Port

Abstract interface for configuration access.
Business logic depends on this interface, not concrete implementations.

SEPARATION OF CONCERNS:
- Business logic depends only on this abstract interface
- Infrastructure layer provides concrete implementations
- Configuration sources (env vars, files, etc.) are hidden from business logic
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, Union
from decimal import Decimal


class ConfigurationPort(ABC):
    """
    Abstract interface for configuration access.
    
    Business logic uses this interface to access configuration
    without knowing the source (environment variables, files, etc.).
    """
    
    @abstractmethod
    def get_database_config(self) -> Dict[str, Any]:
        """
        Get database configuration.
        
        Returns:
            Dictionary with database configuration
        """
        pass
    
    @abstractmethod
    def get_market_data_config(self) -> Dict[str, Any]:
        """
        Get market data configuration.
        
        Returns:
            Dictionary with market data configuration
        """
        pass
    
    @abstractmethod
    def get_risk_config(self) -> Dict[str, Any]:
        """
        Get risk management configuration.
        
        Returns:
            Dictionary with risk configuration
        """
        pass
    
    @abstractmethod
    def get_broker_config(self) -> Dict[str, Any]:
        """
        Get broker configuration.
        
        Returns:
            Dictionary with broker configuration
        """
        pass
    
    @abstractmethod
    def get_trading_config(self) -> Dict[str, Any]:
        """
        Get trading configuration.
        
        Returns:
            Dictionary with trading configuration
        """
        pass
    
    @abstractmethod
    def get_monitoring_config(self) -> Dict[str, Any]:
        """
        Get monitoring and logging configuration.
        
        Returns:
            Dictionary with monitoring configuration
        """
        pass
    
    @abstractmethod
    def get_notification_config(self) -> Dict[str, Any]:
        """
        Get notification configuration.
        
        Returns:
            Dictionary with notification configuration
        """
        pass
    
    @abstractmethod
    def get_string(self, key: str, default: Optional[str] = None) -> Optional[str]:
        """
        Get string configuration value.
        
        Args:
            key: Configuration key
            default: Default value if key not found
            
        Returns:
            Configuration value as string
        """
        pass
    
    @abstractmethod
    def get_int(self, key: str, default: Optional[int] = None) -> int:
        """
        Get integer configuration value.
        
        Args:
            key: Configuration key
            default: Default value if key not found
            
        Returns:
            Configuration value as integer
        """
        pass
    
    @abstractmethod
    def get_float(self, key: str, default: Optional[float] = None) -> float:
        """
        Get float configuration value.
        
        Args:
            key: Configuration key
            default: Default value if key not found
            
        Returns:
            Configuration value as float
        """
        pass
    
    @abstractmethod
    def get_decimal(self, key: str, default: Optional[Decimal] = None) -> Decimal:
        """
        Get decimal configuration value.
        
        Args:
            key: Configuration key
            default: Default value if key not found
            
        Returns:
            Configuration value as Decimal
        """
        pass
    
    @abstractmethod
    def get_bool(self, key: str, default: Optional[bool] = None) -> bool:
        """
        Get boolean configuration value.
        
        Args:
            key: Configuration key
            default: Default value if key not found
            
        Returns:
            Configuration value as boolean
        """
        pass
    
    @abstractmethod
    def get_list(self, key: str, default: Optional[List[str]] = None) -> List[str]:
        """
        Get list configuration value.
        
        Args:
            key: Configuration key
            default: Default value if key not found
            
        Returns:
            Configuration value as list of strings
        """
        pass
    
    @abstractmethod
    def get_dict(self, key: str, default: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Get dictionary configuration value.
        
        Args:
            key: Configuration key
            default: Default value if key not found
            
        Returns:
            Configuration value as dictionary
        """
        pass
    
    @abstractmethod
    def has_key(self, key: str) -> bool:
        """
        Check if configuration key exists.
        
        Args:
            key: Configuration key to check
            
        Returns:
            True if key exists, False otherwise
        """
        pass
    
    @abstractmethod
    def get_all_keys(self) -> List[str]:
        """
        Get all available configuration keys.
        
        Returns:
            List of all configuration keys
        """
        pass
    
    @abstractmethod
    def validate_configuration(self) -> Dict[str, List[str]]:
        """
        Validate all configuration values.
        
        Returns:
            Dictionary with validation errors by section
        """
        pass


class ConfigurationError(Exception):
    """Exception raised for configuration-related errors."""
    
    def __init__(self, message: str, key: Optional[str] = None):
        """
        Initialize configuration error.
        
        Args:
            message: Error message
            key: Configuration key that caused the error
        """
        super().__init__(message)
        self.key = key


class ConfigurationValidationError(ConfigurationError):
    """Exception raised for configuration validation errors."""
    
    def __init__(self, message: str, key: str, value: Any):
        """
        Initialize configuration validation error.
        
        Args:
            message: Error message
            key: Configuration key that failed validation
            value: Invalid value
        """
        super().__init__(message, key)
        self.value = value