#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Constants and configuration values for the trading system."""

from typing import Dict, Any


class TradingConstants:
    """Trading-specific constants."""

    # Market hours (Indian Standard Time)
    MARKET_START_HOUR = 9
    MARKET_START_MINUTE = 15
    MARKET_END_HOUR = 15
    MARKET_END_MINUTE = 30

    # Timezone
    DEFAULT_TIMEZONE = "Asia/Kolkata"

    # Order types
    ORDER_TYPES = {
        "MARKET": "market",
        "LIMIT": "limit",
        "STOP": "stop",
        "STOP_LIMIT": "stop_limit"
    }

    # Order sides
    ORDER_SIDES = {
        "BUY": "buy",
        "SELL": "sell"
    }

    # Signal types
    SIGNAL_TYPES = {
        "BUY": "buy",
        "SELL": "sell",
        "HOLD": "hold"
    }

    # Strategy parameters (default values)
    DEFAULT_STRATEGY_PARAMS = {
        "ma_crossover": {
            "short_window": 20,
            "long_window": 50
        },
        "rsi": {
            "rsi_period": 14,
            "oversold_level": 30.0,
            "overbought_level": 70.0
        },
        "mean_reversion": {
            "lookback_period": 20,
            "zscore_threshold": 2.0
        },
        "bollinger_bands": {
            "period": 20,
            "std_dev_multiplier": 2.0
        }
    }

    # Scanner parameters (default values)
    DEFAULT_SCANNER_PARAMS = {
        "volume_spike": {
            "threshold": 2.0,
            "min_volume": 1000000
        },
        "support_resistance": {
            "lookback_period": 20,
            "tolerance_pct": 0.02
        },
        "momentum": {
            "lookback_period": 10,
            "momentum_threshold": 0.05
        }
    }

    # Risk management constants
    RISK_LIMITS = {
        "max_position_per_symbol": 0.25,  # 25% of portfolio per symbol
        "max_position_total": 1.0,        # 100% total exposure
        "max_daily_loss": 0.05,          # 5% max daily loss
        "max_total_loss": 0.15,          # 15% max total loss
        "var_confidence_level": 0.95     # 95% VaR confidence
    }

    # Commission and fees (Indian market approximations)
    COMMISSION_RATES = {
        "equity_delivery": 0.003,    # 0.3%
        "equity_intraday": 0.0003,   # 0.03%
        "futures": 0.0002,          # 0.02%
        "options": 0.0005           # 0.05%
    }

    # Slippage estimates
    SLIPPAGE_ESTIMATES = {
        "equity_large_cap": 0.001,   # 0.1%
        "equity_mid_cap": 0.002,     # 0.2%
        "equity_small_cap": 0.005,   # 0.5%
        "futures": 0.0005,          # 0.05%
        "options": 0.001            # 0.1%
    }

    # Market data constants
    MARKET_DATA = {
        "default_timeframe": "1m",
        "supported_timeframes": ["1m", "5m", "15m", "1h", "1d"],
        "min_data_points": 50,      # Minimum data points for analysis
        "max_data_points": 10000    # Maximum data points to load at once
    }

    # Performance thresholds
    PERFORMANCE_THRESHOLDS = {
        "min_sharpe_ratio": 1.0,        # Minimum acceptable Sharpe ratio
        "max_drawdown": 0.15,           # Maximum acceptable drawdown (15%)
        "min_win_rate": 0.55,          # Minimum acceptable win rate (55%)
        "min_profit_factor": 1.5       # Minimum profit factor
    }

    # Validation limits
    VALIDATION_LIMITS = {
        "max_price": 1000000.0,         # Maximum valid price
        "min_price": 0.01,             # Minimum valid price
        "max_volume": 100000000,        # Maximum valid volume
        "min_volume": 1,               # Minimum valid volume
        "max_symbol_length": 20,       # Maximum symbol name length
        "min_symbol_length": 1         # Minimum symbol name length
    }


class TechnicalIndicators:
    """Technical indicator constants."""

    # Moving averages
    MA_PERIODS = {
        "very_short": [5, 10],
        "short": [10, 20],
        "medium": [20, 50],
        "long": [50, 200]
    }

    # RSI
    RSI_LEVELS = {
        "oversold": 30.0,
        "neutral_low": 40.0,
        "neutral_high": 60.0,
        "overbought": 70.0
    }

    RSI_PERIODS = [2, 5, 14, 21, 28]

    # Bollinger Bands
    BB_STD_MULTIPLIERS = [1.0, 1.5, 2.0, 2.5]
    BB_PERIODS = [10, 20, 50]

    # MACD
    MACD_CONFIGS = [
        {"fast": 12, "slow": 26, "signal": 9},
        {"fast": 5, "slow": 13, "signal": 5},
        {"fast": 8, "slow": 21, "signal": 8}
    ]

    # ATR
    ATR_PERIODS = [5, 10, 14, 20]
    ATR_MULTIPLIERS = [1.0, 1.5, 2.0, 3.0]

    # Stochastic
    STOCHASTIC_PERIODS = [5, 14, 21]
    STOCHASTIC_LEVELS = {
        "oversold": 20.0,
        "neutral_low": 30.0,
        "neutral_high": 70.0,
        "overbought": 80.0
    }


class DataProcessing:
    """Data processing constants."""

    # Chunk sizes for processing
    DEFAULT_CHUNK_SIZE = 1000
    MAX_CHUNK_SIZE = 10000
    MIN_CHUNK_SIZE = 100

    # Data quality thresholds
    DATA_QUALITY_THRESHOLDS = {
        "min_completion_rate": 0.95,    # 95% data completeness required
        "max_gap_ratio": 0.05,          # Max 5% missing data allowed
        "max_outlier_ratio": 0.01       # Max 1% outliers allowed
    }

    # Validation rules
    VALIDATION_RULES = {
        "price_spike_threshold": 0.50,  # 50% price spike detection
        "volume_spike_threshold": 5.0,  # 5x volume spike detection
        "gap_threshold_minutes": 30      # Max 30min gap in data
    }


class LoggingConstants:
    """Logging configuration constants."""

    # Log levels
    LOG_LEVELS = {
        "DEBUG": 10,
        "INFO": 20,
        "WARNING": 30,
        "ERROR": 40,
        "CRITICAL": 50
    }

    # Log format
    DEFAULT_LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    JSON_LOG_FORMAT = "%(asctime)s %(name)s %(levelname)s %(message)s"

    # Correlation ID header
    CORRELATION_ID_HEADER = "X-Correlation-ID"

    # Log file settings
    MAX_LOG_FILE_SIZE = 10 * 1024 * 1024  # 10MB
    LOG_BACKUP_COUNT = 5


class ErrorCodes:
    """Error code constants."""

    # General errors (1000-1999)
    GENERAL_ERROR = 1000
    CONFIGURATION_ERROR = 1001
    VALIDATION_ERROR = 1002
    DATA_ERROR = 1003

    # Trading errors (2000-2999)
    INSUFFICIENT_FUNDS = 2001
    POSITION_LIMIT_EXCEEDED = 2002
    RISK_LIMIT_EXCEEDED = 2003
    MARKET_CLOSED = 2004
    INVALID_ORDER = 2005

    # Data errors (3000-3999)
    DATA_UNAVAILABLE = 3001
    DATA_QUALITY_ISSUE = 3002
    DATA_FORMAT_ERROR = 3003

    # Strategy errors (4000-4999)
    STRATEGY_ERROR = 4001
    SIGNAL_GENERATION_ERROR = 4002
    INVALID_STRATEGY_CONFIG = 4003


class HTTPStatus:
    """HTTP status code constants."""

    OK = 200
    BAD_REQUEST = 400
    UNAUTHORIZED = 401
    FORBIDDEN = 403
    NOT_FOUND = 404
    INTERNAL_SERVER_ERROR = 500
    SERVICE_UNAVAILABLE = 503


# Create configuration dictionary for easy access
CONFIG = {
    "trading": TradingConstants(),
    "indicators": TechnicalIndicators(),
    "data_processing": DataProcessing(),
    "logging": LoggingConstants(),
    "errors": ErrorCodes(),
    "http": HTTPStatus()
}


def get_config() -> Dict[str, Any]:
    """Get all configuration constants.

    Returns:
        Dictionary containing all configuration constants
    """
    return CONFIG


def get_trading_config() -> TradingConstants:
    """Get trading-specific constants.

    Returns:
        TradingConstants instance
    """
    return CONFIG["trading"]


def get_indicator_config() -> TechnicalIndicators:
    """Get technical indicator constants.

    Returns:
        TechnicalIndicators instance
    """
    return CONFIG["indicators"]


def get_data_config() -> DataProcessing:
    """Get data processing constants.

    Returns:
        DataProcessing instance
    """
    return CONFIG["data_processing"]
