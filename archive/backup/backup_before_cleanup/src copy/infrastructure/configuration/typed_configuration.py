#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Typed Configuration Classes

Type-safe configuration classes that validate settings at startup.
These classes provide strong typing and validation for configuration values.

SEPARATION OF CONCERNS:
- These classes handle configuration validation and type safety
- Business logic uses these typed configurations instead of raw dictionaries
- Configuration sources are abstracted through ConfigurationPort
"""

import logging
from typing import List, Optional, Dict, Any
from decimal import Decimal
from datetime import time
from dataclasses import dataclass
from enum import Enum

from src.application.ports.configuration_port import ConfigurationPort, ConfigurationValidationError

logger = logging.getLogger(__name__)


class TradingMode(str, Enum):
    """Trading mode enumeration."""
    PAPER = "paper"
    LIVE = "live"


class BrokerType(str, Enum):
    """Broker type enumeration."""
    SIMULATED = "simulated"
    INTERACTIVE_BROKERS = "interactive_brokers"
    ALPACA = "alpaca"
    ZERODHA = "zerodha"


class LogLevel(str, Enum):
    """Log level enumeration."""
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


@dataclass(frozen=True)
class DatabaseConfiguration:
    """Type-safe database configuration."""
    host: str
    port: int
    database: str
    username: str
    password: str
    path: str
    max_connections: int
    connection_timeout: int
    
    def __post_init__(self):
        """Validate configuration after initialization."""
        if not (1 <= self.port <= 65535):
            raise ConfigurationValidationError(
                "Database port must be between 1 and 65535", "port", self.port
            )
        
        if self.max_connections < 1:
            raise ConfigurationValidationError(
                "Database max_connections must be positive", "max_connections", self.max_connections
            )
        
        if self.connection_timeout < 1:
            raise ConfigurationValidationError(
                "Database connection_timeout must be positive", "connection_timeout", self.connection_timeout
            )
    
    @classmethod
    def from_config_port(cls, config_port: ConfigurationPort) -> 'DatabaseConfiguration':
        """Create database configuration from configuration port."""
        config = config_port.get_database_config()
        return cls(**config)


@dataclass(frozen=True)
class MarketDataConfiguration:
    """Type-safe market data configuration."""
    data_directory: str
    symbols_file: Optional[str]
    auto_load: bool
    refresh_interval: int
    api_key: Optional[str]
    api_url: Optional[str]
    timeout: int
    
    def __post_init__(self):
        """Validate configuration after initialization."""
        if self.refresh_interval < 1:
            raise ConfigurationValidationError(
                "Market data refresh_interval must be positive", "refresh_interval", self.refresh_interval
            )
        
        if self.timeout < 1:
            raise ConfigurationValidationError(
                "Market data timeout must be positive", "timeout", self.timeout
            )
    
    @classmethod
    def from_config_port(cls, config_port: ConfigurationPort) -> 'MarketDataConfiguration':
        """Create market data configuration from configuration port."""
        config = config_port.get_market_data_config()
        return cls(**config)


@dataclass(frozen=True)
class RiskConfiguration:
    """Type-safe risk management configuration."""
    max_position_size: Decimal
    risk_per_trade: Decimal
    daily_loss_limit: Decimal
    total_loss_limit: Decimal
    max_positions: int
    max_leverage: Decimal
    stop_loss_percentage: Decimal
    
    def __post_init__(self):
        """Validate configuration after initialization."""
        if self.max_position_size <= 0:
            raise ConfigurationValidationError(
                "Max position size must be positive", "max_position_size", self.max_position_size
            )
        
        if not (0 < self.risk_per_trade < 1):
            raise ConfigurationValidationError(
                "Risk per trade must be between 0 and 1", "risk_per_trade", self.risk_per_trade
            )
        
        if self.daily_loss_limit <= 0:
            raise ConfigurationValidationError(
                "Daily loss limit must be positive", "daily_loss_limit", self.daily_loss_limit
            )
        
        if self.total_loss_limit <= 0:
            raise ConfigurationValidationError(
                "Total loss limit must be positive", "total_loss_limit", self.total_loss_limit
            )
        
        if self.max_positions < 1:
            raise ConfigurationValidationError(
                "Max positions must be at least 1", "max_positions", self.max_positions
            )
        
        if self.max_leverage <= 0:
            raise ConfigurationValidationError(
                "Max leverage must be positive", "max_leverage", self.max_leverage
            )
        
        if not (0 < self.stop_loss_percentage < 1):
            raise ConfigurationValidationError(
                "Stop loss percentage must be between 0 and 1", "stop_loss_percentage", self.stop_loss_percentage
            )
    
    @classmethod
    def from_config_port(cls, config_port: ConfigurationPort) -> 'RiskConfiguration':
        """Create risk configuration from configuration port."""
        config = config_port.get_risk_config()
        return cls(**config)


@dataclass(frozen=True)
class BrokerConfiguration:
    """Type-safe broker configuration."""
    broker_type: BrokerType
    api_key: Optional[str]
    api_secret: Optional[str]
    host: str
    port: int
    client_id: int
    connection_timeout: int
    commission_per_trade: Decimal
    slippage_per_trade: Decimal
    
    def __post_init__(self):
        """Validate configuration after initialization."""
        if not (1 <= self.port <= 65535):
            raise ConfigurationValidationError(
                "Broker port must be between 1 and 65535", "port", self.port
            )
        
        if self.client_id < 0:
            raise ConfigurationValidationError(
                "Broker client_id must be non-negative", "client_id", self.client_id
            )
        
        if self.connection_timeout < 1:
            raise ConfigurationValidationError(
                "Broker connection_timeout must be positive", "connection_timeout", self.connection_timeout
            )
        
        if self.commission_per_trade < 0:
            raise ConfigurationValidationError(
                "Commission per trade must be non-negative", "commission_per_trade", self.commission_per_trade
            )
        
        if not (0 <= self.slippage_per_trade < 1):
            raise ConfigurationValidationError(
                "Slippage per trade must be between 0 and 1", "slippage_per_trade", self.slippage_per_trade
            )
    
    @classmethod
    def from_config_port(cls, config_port: ConfigurationPort) -> 'BrokerConfiguration':
        """Create broker configuration from configuration port."""
        config = config_port.get_broker_config()
        
        # Convert broker_type string to enum
        broker_type = BrokerType(config['broker_type'])
        
        return cls(
            broker_type=broker_type,
            api_key=config['api_key'],
            api_secret=config['api_secret'],
            host=config['host'],
            port=config['port'],
            client_id=config['client_id'],
            connection_timeout=config['connection_timeout'],
            commission_per_trade=config['commission_per_trade'],
            slippage_per_trade=config['slippage_per_trade']
        )


@dataclass(frozen=True)
class TradingConfiguration:
    """Type-safe trading configuration."""
    mode: TradingMode
    symbols: List[str]
    market_start: time
    market_end: time
    timezone: str
    initial_capital: Decimal
    enable_short_selling: bool
    
    def __post_init__(self):
        """Validate configuration after initialization."""
        if self.initial_capital <= 0:
            raise ConfigurationValidationError(
                "Initial capital must be positive", "initial_capital", self.initial_capital
            )
        
        if self.market_start >= self.market_end:
            raise ConfigurationValidationError(
                "Market start time must be before market end time", "market_start", self.market_start
            )
    
    @classmethod
    def from_config_port(cls, config_port: ConfigurationPort) -> 'TradingConfiguration':
        """Create trading configuration from configuration port."""
        config = config_port.get_trading_config()
        
        # Convert mode string to enum
        mode = TradingMode(config['mode'])
        
        # Parse time strings
        market_start = time.fromisoformat(config['market_start'])
        market_end = time.fromisoformat(config['market_end'])
        
        return cls(
            mode=mode,
            symbols=config['symbols'],
            market_start=market_start,
            market_end=market_end,
            timezone=config['timezone'],
            initial_capital=config['initial_capital'],
            enable_short_selling=config['enable_short_selling']
        )


@dataclass(frozen=True)
class MonitoringConfiguration:
    """Type-safe monitoring and logging configuration."""
    log_level: LogLevel
    log_file: Optional[str]
    enable_metrics: bool
    metrics_port: int
    enable_dashboard: bool
    dashboard_port: int
    enable_file_logging: bool
    log_rotation_size: int
    
    def __post_init__(self):
        """Validate configuration after initialization."""
        if not (1 <= self.metrics_port <= 65535):
            raise ConfigurationValidationError(
                "Metrics port must be between 1 and 65535", "metrics_port", self.metrics_port
            )
        
        if not (1 <= self.dashboard_port <= 65535):
            raise ConfigurationValidationError(
                "Dashboard port must be between 1 and 65535", "dashboard_port", self.dashboard_port
            )
        
        if self.log_rotation_size < 1024:  # Minimum 1KB
            raise ConfigurationValidationError(
                "Log rotation size must be at least 1024 bytes", "log_rotation_size", self.log_rotation_size
            )
    
    @classmethod
    def from_config_port(cls, config_port: ConfigurationPort) -> 'MonitoringConfiguration':
        """Create monitoring configuration from configuration port."""
        config = config_port.get_monitoring_config()
        
        # Convert log_level string to enum
        log_level = LogLevel(config['log_level'])
        
        return cls(
            log_level=log_level,
            log_file=config['log_file'],
            enable_metrics=config['enable_metrics'],
            metrics_port=config['metrics_port'],
            enable_dashboard=config['enable_dashboard'],
            dashboard_port=config['dashboard_port'],
            enable_file_logging=config['enable_file_logging'],
            log_rotation_size=config['log_rotation_size']
        )


@dataclass(frozen=True)
class NotificationConfiguration:
    """Type-safe notification configuration."""
    email_enabled: bool
    email_recipients: List[str]
    email_smtp_host: Optional[str]
    email_smtp_port: int
    email_username: Optional[str]
    email_password: Optional[str]
    sms_enabled: bool
    sms_recipients: List[str]
    webhook_enabled: bool
    webhook_urls: List[str]
    
    def __post_init__(self):
        """Validate configuration after initialization."""
        if self.email_enabled and not self.email_smtp_host:
            raise ConfigurationValidationError(
                "Email SMTP host is required when email is enabled", "email_smtp_host", self.email_smtp_host
            )
        
        if self.email_enabled and not (1 <= self.email_smtp_port <= 65535):
            raise ConfigurationValidationError(
                "Email SMTP port must be between 1 and 65535", "email_smtp_port", self.email_smtp_port
            )
        
        if self.email_enabled and not self.email_recipients:
            raise ConfigurationValidationError(
                "Email recipients are required when email is enabled", "email_recipients", self.email_recipients
            )
        
        if self.sms_enabled and not self.sms_recipients:
            raise ConfigurationValidationError(
                "SMS recipients are required when SMS is enabled", "sms_recipients", self.sms_recipients
            )
        
        if self.webhook_enabled and not self.webhook_urls:
            raise ConfigurationValidationError(
                "Webhook URLs are required when webhooks are enabled", "webhook_urls", self.webhook_urls
            )
    
    @classmethod
    def from_config_port(cls, config_port: ConfigurationPort) -> 'NotificationConfiguration':
        """Create notification configuration from configuration port."""
        config = config_port.get_notification_config()
        return cls(**config)


@dataclass(frozen=True)
class SystemConfiguration:
    """Complete system configuration with all subsystems."""
    database: DatabaseConfiguration
    market_data: MarketDataConfiguration
    risk: RiskConfiguration
    broker: BrokerConfiguration
    trading: TradingConfiguration
    monitoring: MonitoringConfiguration
    notifications: NotificationConfiguration
    
    @classmethod
    def from_config_port(cls, config_port: ConfigurationPort) -> 'SystemConfiguration':
        """Create complete system configuration from configuration port."""
        logger.info("Loading and validating system configuration...")
        
        try:
            # Load and validate each configuration section
            database = DatabaseConfiguration.from_config_port(config_port)
            market_data = MarketDataConfiguration.from_config_port(config_port)
            risk = RiskConfiguration.from_config_port(config_port)
            broker = BrokerConfiguration.from_config_port(config_port)
            trading = TradingConfiguration.from_config_port(config_port)
            monitoring = MonitoringConfiguration.from_config_port(config_port)
            notifications = NotificationConfiguration.from_config_port(config_port)
            
            logger.info("System configuration loaded and validated successfully")
            
            return cls(
                database=database,
                market_data=market_data,
                risk=risk,
                broker=broker,
                trading=trading,
                monitoring=monitoring,
                notifications=notifications
            )
            
        except Exception as e:
            logger.error(f"Failed to load system configuration: {e}")
            raise
    
    def validate_cross_section_constraints(self) -> List[str]:
        """Validate constraints that span multiple configuration sections."""
        errors = []
        
        # Check that dashboard and metrics ports don't conflict
        if (self.monitoring.enable_dashboard and self.monitoring.enable_metrics and
            self.monitoring.dashboard_port == self.monitoring.metrics_port):
            errors.append("Dashboard and metrics ports cannot be the same")
        
        # Check that initial capital is reasonable for risk limits
        if self.trading.initial_capital < self.risk.daily_loss_limit:
            errors.append("Initial capital should be greater than daily loss limit")
        
        if self.trading.initial_capital < self.risk.total_loss_limit:
            errors.append("Initial capital should be greater than total loss limit")
        
        # Check that max position size is reasonable for initial capital
        max_total_exposure = self.risk.max_position_size * self.risk.max_positions
        if max_total_exposure > self.trading.initial_capital * 2:  # Allow 2x leverage
            errors.append("Maximum total exposure (max_position_size * max_positions) is too high relative to initial capital")
        
        # Check broker configuration consistency
        if (self.broker.broker_type != BrokerType.SIMULATED and 
            self.trading.mode == TradingMode.LIVE and
            not self.broker.api_key):
            errors.append("API key is required for live trading with real brokers")
        
        return errors
    
    def get_summary(self) -> Dict[str, Any]:
        """Get a summary of the configuration (without sensitive data)."""
        return {
            'database': {
                'host': self.database.host,
                'port': self.database.port,
                'database': self.database.database,
                'max_connections': self.database.max_connections
            },
            'market_data': {
                'data_directory': self.market_data.data_directory,
                'auto_load': self.market_data.auto_load,
                'refresh_interval': self.market_data.refresh_interval
            },
            'risk': {
                'max_position_size': float(self.risk.max_position_size),
                'risk_per_trade': float(self.risk.risk_per_trade),
                'max_positions': self.risk.max_positions
            },
            'broker': {
                'broker_type': self.broker.broker_type.value,
                'host': self.broker.host,
                'port': self.broker.port
            },
            'trading': {
                'mode': self.trading.mode.value,
                'symbols_count': len(self.trading.symbols),
                'initial_capital': float(self.trading.initial_capital)
            },
            'monitoring': {
                'log_level': self.monitoring.log_level.value,
                'enable_metrics': self.monitoring.enable_metrics,
                'enable_dashboard': self.monitoring.enable_dashboard
            },
            'notifications': {
                'email_enabled': self.notifications.email_enabled,
                'sms_enabled': self.notifications.sms_enabled,
                'webhook_enabled': self.notifications.webhook_enabled
            }
        }