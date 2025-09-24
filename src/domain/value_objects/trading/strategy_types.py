#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Strategy Domain Types

Shared types used across strategy interfaces to avoid circular imports.
This module contains ONLY type definitions and value objects.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional, Union
from datetime import datetime
from decimal import Decimal
from enum import Enum

# Import domain value objects
from src.domain.value_objects.market_data.symbol import Symbol as TradingSymbol
from src.domain.value_objects.portfolio.price import Price
from src.domain.value_objects.portfolio.quantity import Quantity
from src.domain.value_objects.portfolio.money import Money


class SignalType(str, Enum):
    """Standardized trading signal types."""
    BUY = "BUY"
    SELL = "SELL" 
    HOLD = "HOLD"
    EXIT = "EXIT"  # For closing positions
    LONG = "LONG"  # Alias for BUY (legacy compatibility)
    SHORT = "SHORT"  # For short selling


@dataclass(frozen=True)
class Signal:
    """Production-ready trading signal with full validation."""
    symbol: TradingSymbol
    signal_type: SignalType
    timestamp: datetime
    price: Optional[Price] = None
    quantity: Optional[Quantity] = None
    confidence: float = 1.0
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def __post_init__(self):
        """Validate signal after creation."""
        if not (0.0 <= self.confidence <= 1.0):
            raise ValueError(f"Confidence must be between 0 and 1, got {self.confidence}")
        
        if self.signal_type in [SignalType.BUY, SignalType.SELL, SignalType.LONG, SignalType.SHORT]:
            if self.quantity is None:
                raise ValueError(f"Quantity required for {self.signal_type} signals")
    
    def is_entry_signal(self) -> bool:
        """Check if this is an entry signal."""
        return self.signal_type in [SignalType.BUY, SignalType.LONG, SignalType.SHORT]
    
    def is_exit_signal(self) -> bool:
        """Check if this is an exit signal."""
        return self.signal_type in [SignalType.SELL, SignalType.EXIT]


@dataclass(frozen=True)
class Bar:
    """OHLCV bar data."""
    symbol: TradingSymbol
    timestamp: datetime
    open: Price
    high: Price
    low: Price
    close: Price
    volume: Quantity
    timeframe: str = "1min"
    
    def __post_init__(self):
        """Validate bar data."""
        if self.high.value < max(self.open.value, self.close.value):
            raise ValueError("High price cannot be less than open or close")
        if self.low.value > min(self.open.value, self.close.value):
            raise ValueError("Low price cannot be greater than open or close")


@dataclass(frozen=True)
class Tick:
    """Individual tick data."""
    symbol: TradingSymbol
    timestamp: datetime
    price: Price
    size: Quantity
    side: str  # "BUY" or "SELL"
    exchange: str = "NSE"


@dataclass(frozen=True)
class Order:
    """Trading order representation."""
    symbol: TradingSymbol
    side: str  # "BUY" or "SELL"
    quantity: Quantity
    order_type: str  # "MARKET", "LIMIT", "STOP"
    price: Optional[Price] = None
    timestamp: Optional[datetime] = None
    order_id: Optional[str] = None


@dataclass(frozen=True)
class Fill:
    """Order fill representation."""
    order_id: str
    symbol: TradingSymbol
    side: str
    quantity: Quantity
    price: Price
    timestamp: datetime
    commission: Money = field(default_factory=lambda: Money.zero())


class TradingMode(str, Enum):
    """Trading execution modes."""
    BACKTEST = "BACKTEST"
    PAPER = "PAPER"
    LIVE = "LIVE"


@dataclass(frozen=True)
class StrategyContext:
    """Context passed to strategies - encapsulates environment state."""
    mode: TradingMode
    config: Dict[str, Any]
    portfolio_state: Dict[str, Any]
    current_time: datetime = field(default_factory=datetime.now)
    
    def is_backtest(self) -> bool:
        """Check if running in backtest mode."""
        return self.mode == TradingMode.BACKTEST

    def is_paper_trading(self) -> bool:
        """Check if running in paper trading mode."""
        return self.mode == TradingMode.PAPER

    def is_live_trading(self) -> bool:
        """Check if running in live trading mode."""
        return self.mode == TradingMode.LIVE

    def get_current_cash(self) -> Money:
        """Get current cash balance."""
        cash_value = self.portfolio_state.get('cash', 0.0)
        return Money(value=Decimal(str(cash_value)))

    def get_position(self, symbol: TradingSymbol) -> int:
        """Get current position for symbol (positive=long, negative=short, 0=no position)."""
        positions = self.portfolio_state.get('positions', {})
        symbol_str = symbol.value if hasattr(symbol, 'value') else str(symbol)
        return positions.get(symbol_str, 0)

