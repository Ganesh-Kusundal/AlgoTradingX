#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Configuration management for the AlgoTrading system."""

from pathlib import Path
from typing import List, Optional, Dict, Any, Union
from pydantic import BaseModel, Field, validator
from pydantic.types import FilePath, DirectoryPath


class DatabaseConfig(BaseModel):
    """Database configuration."""
    path: str = Field(default="data/trading.db", description="Path to DuckDB database file")
    max_connections: int = Field(default=10, description="Maximum number of database connections")
    connection_timeout: int = Field(default=30, description="Connection timeout in seconds")


class MarketDataConfig(BaseModel):
    """Market data configuration."""
    data_directory: DirectoryPath = Field(default=Path("data"), description="Directory containing market data")
    symbols_file: Optional[FilePath] = Field(default=None, description="Path to symbols file")
    auto_load: bool = Field(default=True, description="Automatically load data on startup")
    refresh_interval: int = Field(default=300, description="Data refresh interval in seconds")


class StrategyConfig(BaseModel):
    """Strategy configuration."""
    name: str = Field(..., description="Strategy name")
    parameters: Dict[str, Any] = Field(default_factory=dict, description="Strategy parameters")

    @validator('name')
    def validate_strategy_name(cls, v):
        """Validate strategy name."""
        valid_strategies = [
            'ma_crossover', 'rsi', 'mean_reversion',
            'bollinger_bands', 'macd', 'stochastic'
        ]
        if v not in valid_strategies:
            raise ValueError(f"Strategy must be one of: {valid_strategies}")
        return v


class RiskConfig(BaseModel):
    """Risk management configuration."""
    max_position_size: float = Field(default=10000.0, description="Maximum position size per trade")
    risk_per_trade: float = Field(default=0.02, description="Risk per trade as decimal (0.02 = 2%)")
    daily_loss_limit: float = Field(default=5000.0, description="Maximum daily loss limit")
    total_loss_limit: float = Field(default=25000.0, description="Maximum total loss limit")
    max_positions: int = Field(default=10, description="Maximum number of open positions")

    @validator('risk_per_trade')
    def validate_risk_per_trade(cls, v):
        """Validate risk per trade is reasonable."""
        if not 0 < v < 1:
            raise ValueError("Risk per trade must be between 0 and 1")
        return v


class BrokerConfig(BaseModel):
    """Broker configuration."""
    broker_type: str = Field(default="simulated", description="Broker type (simulated, interactive_brokers)")
    api_key: Optional[str] = Field(default=None, description="Broker API key")
    api_secret: Optional[str] = Field(default=None, description="Broker API secret")
    host: str = Field(default="localhost", description="Broker host")
    port: int = Field(default=7497, description="Broker port")
    client_id: int = Field(default=1, description="Client ID")
    connection_timeout: int = Field(default=30, description="Connection timeout in seconds")


class MonitoringConfig(BaseModel):
    """Monitoring and logging configuration."""
    log_level: str = Field(default="INFO", description="Logging level")
    log_file: Optional[FilePath] = Field(default=None, description="Log file path")
    enable_metrics: bool = Field(default=True, description="Enable metrics collection")
    metrics_port: int = Field(default=8000, description="Metrics server port")
    enable_dashboard: bool = Field(default=True, description="Enable web dashboard")
    dashboard_port: int = Field(default=8501, description="Dashboard port")


class BacktestingConfig(BaseModel):
    """Backtesting configuration."""
    start_date: str = Field(..., description="Backtest start date (YYYY-MM-DD)")
    end_date: str = Field(..., description="Backtest end date (YYYY-MM-DD)")
    initial_capital: float = Field(default=100000.0, description="Initial capital for backtest")
    commission_per_trade: float = Field(default=10.0, description="Commission per trade")
    slippage_per_trade: float = Field(default=0.001, description="Slippage per trade (0.001 = 0.1%)")

    @validator('start_date', 'end_date')
    def validate_date_format(cls, v):
        """Validate date format."""
        from datetime import datetime
        try:
            datetime.strptime(v, '%Y-%m-%d')
            return v
        except ValueError:
            raise ValueError("Date must be in YYYY-MM-DD format")


class TradingConfig(BaseModel):
    """Trading configuration."""
    mode: str = Field(default="paper", description="Trading mode (paper, live)")
    symbols: List[str] = Field(default_factory=list, description="Trading symbols")
    market_hours: Dict[str, str] = Field(
        default_factory=lambda: {
            "start": "09:15",
            "end": "15:30",
            "timezone": "Asia/Kolkata"
        },
        description="Market hours configuration"
    )

    @validator('mode')
    def validate_trading_mode(cls, v):
        """Validate trading mode."""
        if v not in ['paper', 'live']:
            raise ValueError("Trading mode must be 'paper' or 'live'")
        return v


class NotificationConfig(BaseModel):
    """Notification configuration."""
    email_enabled: bool = Field(default=False, description="Enable email notifications")
    email_recipients: List[str] = Field(default_factory=list, description="Email recipients")
    sms_enabled: bool = Field(default=False, description="Enable SMS notifications")
    sms_recipients: List[str] = Field(default_factory=list, description="SMS recipients")
    webhook_enabled: bool = Field(default=False, description="Enable webhook notifications")
    webhook_urls: List[str] = Field(default_factory=list, description="Webhook URLs")


class SystemConfig(BaseModel):
    """Main system configuration."""
    database: DatabaseConfig = Field(default_factory=DatabaseConfig)
    market_data: MarketDataConfig = Field(default_factory=MarketDataConfig)
    risk: RiskConfig = Field(default_factory=RiskConfig)
    broker: BrokerConfig = Field(default_factory=BrokerConfig)
    monitoring: MonitoringConfig = Field(default_factory=MonitoringConfig)
    notifications: NotificationConfig = Field(default_factory=NotificationConfig)

    @classmethod
    def from_env(cls) -> 'SystemConfig':
        """Create configuration from environment variables."""
        return cls()

    def to_dict(self) -> Dict[str, Any]:
        """Convert configuration to dictionary."""
        return self.dict()

    def save_to_file(self, file_path: Union[str, Path]) -> None:
        """Save configuration to YAML file."""
        import yaml

        file_path = Path(file_path)
        with open(file_path, 'w') as f:
            yaml.safe_dump(self.to_dict(), f, default_flow_style=False)

    @classmethod
    def load_from_file(cls, file_path: Union[str, Path]) -> 'SystemConfig':
        """Load configuration from YAML file."""
        import yaml

        file_path = Path(file_path)
        with open(file_path, 'r') as f:
            data = yaml.safe_load(f)

        return cls(**data)


# Default configuration instance
default_config = SystemConfig()

# Configuration file paths
CONFIG_DIR = Path("config")
CONFIG_DIR.mkdir(exist_ok=True)

DEFAULT_CONFIG_FILE = CONFIG_DIR / "default.yaml"
DEVELOPMENT_CONFIG_FILE = CONFIG_DIR / "development.yaml"
PRODUCTION_CONFIG_FILE = CONFIG_DIR / "production.yaml"

# Save default configuration
if not DEFAULT_CONFIG_FILE.exists():
    default_config.save_to_file(DEFAULT_CONFIG_FILE)
