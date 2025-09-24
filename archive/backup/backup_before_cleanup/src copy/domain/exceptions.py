#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Domain-specific exceptions for the trading system."""

from typing import Optional, Dict, Any
from datetime import datetime
from src.config.constants import ErrorCodes


class TradingSystemError(Exception):
    """Base exception for all trading system errors."""

    def __init__(self, message: str, error_code: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message)
        self.error_code = error_code
        self.details = details or {}
        self.timestamp = datetime.now()

    def __str__(self) -> str:
        """String representation of the error."""
        if self.details:
            details_str = ", ".join(f"{k}={v}" for k, v in self.details.items())
            return f"{self.message} (Code: {self.error_code}, Details: {details_str})"
        return f"{self.message} (Code: {self.error_code})"


class ValidationError(TradingSystemError):
    """Raised when input validation fails."""

    def __init__(self, message: str, field: str, value: Any, details: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=message,
            error_code='VALIDATION_ERROR',
            details={
                'field': field,
                'invalid_value': value,
                **(details or {})
            }
        )


class DataError(TradingSystemError):
    """Base class for data-related errors."""
    pass


class MarketDataError(DataError):
    """Raised when there are issues with market data."""

    def __init__(self, message: str, symbol: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=message,
            error_code='MARKET_DATA_ERROR',
            details={
                'symbol': symbol,
                **(details or {})
            }
        )


class DatabaseError(DataError):
    """Raised when database operations fail."""

    def __init__(self, message: str, operation: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=message,
            error_code='DATABASE_ERROR',
            details={
                'operation': operation,
                **(details or {})
            }
        )


class ConfigurationError(TradingSystemError):
    """Raised when configuration is invalid."""

    def __init__(self, message: str, config_key: str = None, details: Optional[Dict[str, Any]] = None):
        error_details = {}
        if config_key:
            error_details['config_key'] = config_key
        if details:
            error_details.update(details)

        super().__init__(
            message=message,
            error_code='CONFIGURATION_ERROR',
            details=error_details
        )


class TradingExecutionError(TradingSystemError):
    """Base class for trading execution errors."""

    def __init__(self, message: str, symbol: str = None, order_id: str = None, details: Optional[Dict[str, Any]] = None):
        error_details = {}
        if symbol:
            error_details['symbol'] = symbol
        if order_id:
            error_details['order_id'] = order_id
        if details:
            error_details.update(details)

        super().__init__(
            message=message,
            error_code='TRADING_EXECUTION_ERROR',
            details=error_details
        )


class InsufficientFundsError(TradingExecutionError):
    """Raised when there are insufficient funds for a trade."""

    def __init__(self, required_amount: float, available_amount: float, symbol: str = None):
        super().__init__(
            message=f"Insufficient funds: required {required_amount}, available {available_amount}",
            symbol=symbol,
            error_code='INSUFFICIENT_FUNDS',
            details={
                'required_amount': required_amount,
                'available_amount': available_amount
            }
        )


class PositionLimitError(TradingExecutionError):
    """Raised when position limits are exceeded."""

    def __init__(self, symbol: str, requested_quantity: int, max_position: int, current_position: int):
        super().__init__(
            message=f"Position limit exceeded for {symbol}: requested {requested_quantity}, max {max_position}",
            symbol=symbol,
            error_code='POSITION_LIMIT_EXCEEDED',
            details={
                'requested_quantity': requested_quantity,
                'max_position': max_position,
                'current_position': current_position
            }
        )


class RiskLimitError(TradingExecutionError):
    """Raised when risk limits are exceeded."""

    def __init__(self, risk_type: str, current_value: float, limit_value: float, symbol: str = None):
        super().__init__(
            message=f"Risk limit exceeded: {risk_type} {current_value} > limit {limit_value}",
            symbol=symbol,
            error_code='RISK_LIMIT_EXCEEDED',
            details={
                'risk_type': risk_type,
                'current_value': current_value,
                'limit_value': limit_value
            }
        )


class MarketClosedError(TradingExecutionError):
    """Raised when attempting to trade when market is closed."""

    def __init__(self, symbol: str = None, market_hours: str = None):
        super().__init__(
            message="Market is closed for trading",
            symbol=symbol,
            error_code='MARKET_CLOSED',
            details={'market_hours': market_hours} if market_hours else {}
        )


class InvalidOrderError(TradingExecutionError):
    """Raised when order parameters are invalid."""

    def __init__(self, message: str, symbol: str = None, order_params: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=message,
            symbol=symbol,
            error_code='INVALID_ORDER',
            details={'order_params': order_params} if order_params else {}
        )


class DataUnavailableError(MarketDataError):
    """Raised when market data is unavailable."""

    def __init__(self, symbol: str, data_source: str, timeframe: str = None):
        super().__init__(
            message=f"Data unavailable for {symbol} from {data_source}",
            symbol=symbol,
            error_code='DATA_UNAVAILABLE',
            details={'data_source': data_source, 'timeframe': timeframe} if timeframe else {'data_source': data_source}
        )


class DataQualityError(MarketDataError):
    """Raised when data quality issues are detected."""

    def __init__(self, symbol: str, issue: str, severity: str = "warning"):
        super().__init__(
            message=f"Data quality issue for {symbol}: {issue}",
            symbol=symbol,
            error_code='DATA_QUALITY_ISSUE',
            details={'issue': issue, 'severity': severity}
        )


class StrategyError(TradingSystemError):
    """Base class for strategy-related errors."""

    def __init__(self, strategy_name: str, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=message,
            error_code='STRATEGY_ERROR',
            details={'strategy_name': strategy_name, **(details or {})}
        )


class SignalGenerationError(StrategyError):
    """Raised when signal generation fails."""

    def __init__(self, strategy_name: str, symbol: str, message: str):
        super().__init__(
            strategy_name=strategy_name,
            message=message,
            error_code='SIGNAL_GENERATION_ERROR',
            details={'symbol': symbol}
        )


class InvalidStrategyConfigError(StrategyError):
    """Raised when strategy configuration is invalid."""

    def __init__(self, strategy_name: str, config_issue: str):
        super().__init__(
            strategy_name=strategy_name,
            message=f"Invalid configuration: {config_issue}",
            error_code='INVALID_STRATEGY_CONFIG',
            details={'config_issue': config_issue}
        )

class PositionError(TradingSystemError):
    """Raised when position-related operations fail."""
    def __init__(self, message: str, symbol: str, operation: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=message,
            error_code='POSITION_ERROR',
            details={
                'symbol': symbol,
                'operation': operation,
                **(details or {})
            }
        )

class OrderError(TradingSystemError):
    """Base class for order-related errors."""
    pass

class OrderValidationError(OrderError):
    """Raised when order validation fails."""
    def __init__(self, message: str, order_id: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=message,
            error_code='ORDER_VALIDATION_ERROR',
            details={
                'order_id': order_id,
                **(details or {})
            }
        )

class OrderExecutionError(OrderError):
    """Raised when order execution fails."""
    def __init__(self, message: str, order_id: str, reason: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=message,
            error_code='ORDER_EXECUTION_ERROR',
            details={
                'order_id': order_id,
                'failure_reason': reason,
                **(details or {})
            }
        )

class RiskError(TradingSystemError):
    """Raised when risk limits are breached."""
    def __init__(self, message: str, limit_type: str, current_value: float, limit_value: float, details: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=message,
            error_code='RISK_LIMIT_ERROR',
            details={
                'limit_type': limit_type,
                'current_value': current_value,
                'limit_value': limit_value,
                **(details or {})
            }
        )

class ConfigurationError(TradingSystemError):
    """Raised when system configuration is invalid."""
    def __init__(self, message: str, component: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=message,
            error_code='CONFIGURATION_ERROR',
            details={
                'component': component,
                **(details or {})
            }
        )
# Data Access Exceptions
class DataAccessError(DataError):
    """Raised when data access operations fail."""
    
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=message,
            error_code='DATA_ACCESS_ERROR',
            details=details
        )


class SymbolNotFoundError(DataError):
    """Raised when a requested symbol is not found."""
    
    def __init__(self, symbol: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=f"Symbol '{symbol}' not found",
            error_code='SYMBOL_NOT_FOUND',
            details={
                'symbol': symbol,
                **(details or {})
            }
        )


class QueryExecutionError(DataError):
    """Raised when query execution fails."""
    
    def __init__(self, message: str, query: str = None, details: Optional[Dict[str, Any]] = None):
        error_details = details or {}
        if query:
            error_details['query'] = query
            
        super().__init__(
            message=message,
            error_code='QUERY_EXECUTION_ERROR',
            details=error_details
        )


class InvalidQueryError(DataError):
    """Raised when a query is malformed or invalid."""
    
    def __init__(self, message: str, query: str = None, details: Optional[Dict[str, Any]] = None):
        error_details = details or {}
        if query:
            error_details['query'] = query
            
        super().__init__(
            message=message,
            error_code='INVALID_QUERY_ERROR',
            details=error_details
        )