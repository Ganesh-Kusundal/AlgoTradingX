#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Market Data Point Value Object

Represents a single OHLCV data point with validation and business rules.
Immutable value object following DDD principles.
"""

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import ClassVar, Optional

from .symbol import Symbol


@dataclass(frozen=True)
class Price:
    """
    Price value object with decimal precision.
    
    Ensures accurate price calculations without floating-point errors.
    """
    
    value: Decimal
    
    # Business constraints
    MIN_PRICE: ClassVar[Decimal] = Decimal('0.0001')  # Minimum tick size
    MAX_PRICE: ClassVar[Decimal] = Decimal('1000000')  # Maximum reasonable price
    
    def __post_init__(self):
        """Validate price on creation."""
        if not self.is_valid():
            raise ValueError(f"Invalid price: {self.value}. {self._get_validation_error()}")
    
    def is_valid(self) -> bool:
        """Check if price is valid."""
        if not isinstance(self.value, Decimal):
            return False
        return self.MIN_PRICE <= self.value <= self.MAX_PRICE
    
    def _get_validation_error(self) -> str:
        """Get validation error message."""
        if not isinstance(self.value, Decimal):
            return "Price must be a Decimal"
        if self.value < self.MIN_PRICE:
            return f"Price too low (minimum {self.MIN_PRICE})"
        if self.value > self.MAX_PRICE:
            return f"Price too high (maximum {self.MAX_PRICE})"
        return "Unknown validation error"
    
    def to_float(self) -> float:
        """Convert to float for compatibility."""
        return float(self.value)
    
    def __str__(self) -> str:
        return str(self.value)
    
    def __float__(self) -> float:
        return float(self.value)
    
    @classmethod
    def from_float(cls, value: float) -> 'Price':
        """Create Price from float."""
        return cls(Decimal(str(value)))
    
    @classmethod
    def from_string(cls, value: str) -> 'Price':
        """Create Price from string."""
        return cls(Decimal(value))


@dataclass(frozen=True)
class Volume:
    """
    Volume value object with validation.
    
    Represents trading volume with business constraints.
    """
    
    value: int
    
    # Business constraints
    MIN_VOLUME: ClassVar[int] = 0
    MAX_VOLUME: ClassVar[int] = 10**12  # 1 trillion shares max
    
    def __post_init__(self):
        """Validate volume on creation."""
        if not self.is_valid():
            raise ValueError(f"Invalid volume: {self.value}. {self._get_validation_error()}")
    
    def is_valid(self) -> bool:
        """Check if volume is valid."""
        if not isinstance(self.value, int):
            return False
        return self.MIN_VOLUME <= self.value <= self.MAX_VOLUME
    
    def _get_validation_error(self) -> str:
        """Get validation error message."""
        if not isinstance(self.value, int):
            return "Volume must be an integer"
        if self.value < self.MIN_VOLUME:
            return f"Volume cannot be negative"
        if self.value > self.MAX_VOLUME:
            return f"Volume too high (maximum {self.MAX_VOLUME})"
        return "Unknown validation error"
    
    def __str__(self) -> str:
        return str(self.value)
    
    def __int__(self) -> int:
        return self.value
    
    @classmethod
    def from_float(cls, value: float) -> 'Volume':
        """Create Volume from float (rounds to integer)."""
        return cls(int(round(value)))


@dataclass(frozen=True)
class MarketDataPoint:
    """
    Complete OHLCV market data point.
    
    Represents a single bar of market data with full validation
    and business rules enforcement.
    
    Examples:
        >>> data_point = MarketDataPoint(
        ...     symbol=Symbol("AAPL"),
        ...     timestamp=datetime(2024, 1, 15, 9, 30),
        ...     open_price=Price.from_float(150.25),
        ...     high_price=Price.from_float(151.00),
        ...     low_price=Price.from_float(149.50),
        ...     close_price=Price.from_float(150.75),
        ...     volume=Volume(1000000)
        ... )
        >>> data_point.is_valid()
        True
        >>> data_point.price_range
        Decimal('1.50')
    """
    
    symbol: Symbol
    timestamp: datetime
    open_price: Price
    high_price: Price
    low_price: Price
    close_price: Price
    volume: Volume
    
    def __post_init__(self):
        """Validate market data point on creation."""
        if not self.is_valid():
            raise ValueError(f"Invalid market data point: {self._get_validation_error()}")
    
    def is_valid(self) -> bool:
        """
        Check if market data point is valid according to business rules.
        
        Returns:
            True if valid, False otherwise
        """
        # Basic type validation
        if not all([
            isinstance(self.symbol, Symbol),
            isinstance(self.timestamp, datetime),
            isinstance(self.open_price, Price),
            isinstance(self.high_price, Price),
            isinstance(self.low_price, Price),
            isinstance(self.close_price, Price),
            isinstance(self.volume, Volume)
        ]):
            return False
        
        # OHLC validation rules
        if not self._validate_ohlc_relationships():
            return False
            
        return True
    
    def _validate_ohlc_relationships(self) -> bool:
        """Validate OHLC price relationships."""
        # High must be >= all other prices
        if not (self.high_price.value >= self.open_price.value and
                self.high_price.value >= self.low_price.value and
                self.high_price.value >= self.close_price.value):
            return False
            
        # Low must be <= all other prices
        if not (self.low_price.value <= self.open_price.value and
                self.low_price.value <= self.high_price.value and
                self.low_price.value <= self.close_price.value):
            return False
            
        return True
    
    def _get_validation_error(self) -> str:
        """Get detailed validation error message."""
        if not isinstance(self.symbol, Symbol):
            return "Invalid symbol"
        if not isinstance(self.timestamp, datetime):
            return "Invalid timestamp"
        if not isinstance(self.open_price, Price):
            return "Invalid open price"
        if not isinstance(self.high_price, Price):
            return "Invalid high price"
        if not isinstance(self.low_price, Price):
            return "Invalid low price"
        if not isinstance(self.close_price, Price):
            return "Invalid close price"
        if not isinstance(self.volume, Volume):
            return "Invalid volume"
            
        if not self._validate_ohlc_relationships():
            return "Invalid OHLC relationships (high must be highest, low must be lowest)"
            
        return "Unknown validation error"
    
    @property
    def price_range(self) -> Decimal:
        """
        Calculate price range (high - low).
        
        Returns:
            Price range as Decimal
        """
        return self.high_price.value - self.low_price.value
    
    @property
    def body_size(self) -> Decimal:
        """
        Calculate candlestick body size (abs(close - open)).
        
        Returns:
            Body size as Decimal
        """
        return abs(self.close_price.value - self.open_price.value)
    
    @property
    def upper_shadow(self) -> Decimal:
        """
        Calculate upper shadow length.
        
        Returns:
            Upper shadow length as Decimal
        """
        body_high = max(self.open_price.value, self.close_price.value)
        return self.high_price.value - body_high
    
    @property
    def lower_shadow(self) -> Decimal:
        """
        Calculate lower shadow length.
        
        Returns:
            Lower shadow length as Decimal
        """
        body_low = min(self.open_price.value, self.close_price.value)
        return body_low - self.low_price.value
    
    @property
    def is_bullish(self) -> bool:
        """
        Check if candle is bullish (close > open).
        
        Returns:
            True if bullish, False otherwise
        """
        return self.close_price.value > self.open_price.value
    
    @property
    def is_bearish(self) -> bool:
        """
        Check if candle is bearish (close < open).
        
        Returns:
            True if bearish, False otherwise
        """
        return self.close_price.value < self.open_price.value
    
    @property
    def is_doji(self) -> bool:
        """
        Check if candle is a doji (open ≈ close).
        
        Returns:
            True if doji, False otherwise
        """
        # Consider doji if body is less than 0.1% of the range
        if self.price_range == 0:
            return True
        body_ratio = self.body_size / self.price_range
        return body_ratio < Decimal('0.001')
    
    def percentage_change(self) -> Decimal:
        """
        Calculate percentage change from open to close.
        
        Returns:
            Percentage change as Decimal
        """
        if self.open_price.value == 0:
            return Decimal('0')
        return ((self.close_price.value - self.open_price.value) / self.open_price.value) * 100
    
    def to_dict(self) -> dict:
        """
        Convert to dictionary for serialization.
        
        Returns:
            Dictionary representation
        """
        return {
            'symbol': self.symbol.value,
            'timestamp': self.timestamp.isoformat(),
            'open': float(self.open_price.value),
            'high': float(self.high_price.value),
            'low': float(self.low_price.value),
            'close': float(self.close_price.value),
            'volume': self.volume.value
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'MarketDataPoint':
        """
        Create MarketDataPoint from dictionary.
        
        Args:
            data: Dictionary with OHLCV data
            
        Returns:
            MarketDataPoint instance
        """
        return cls(
            symbol=Symbol(data['symbol']),
            timestamp=datetime.fromisoformat(data['timestamp']),
            open_price=Price.from_float(data['open']),
            high_price=Price.from_float(data['high']),
            low_price=Price.from_float(data['low']),
            close_price=Price.from_float(data['close']),
            volume=Volume(int(data['volume']))
        )
    
    @classmethod
    def from_series(cls, symbol: Symbol, series_data: dict) -> 'MarketDataPoint':
        """
        Create MarketDataPoint from pandas Series-like data.
        
        Args:
            symbol: Trading symbol
            series_data: Dictionary with timestamp and OHLCV data
            
        Returns:
            MarketDataPoint instance
        """
        return cls(
            symbol=symbol,
            timestamp=series_data['timestamp'],
            open_price=Price.from_float(series_data['open']),
            high_price=Price.from_float(series_data['high']),
            low_price=Price.from_float(series_data['low']),
            close_price=Price.from_float(series_data['close']),
            volume=Volume.from_float(series_data['volume'])
        )
    
    def __str__(self) -> str:
        """String representation."""
        return f"{self.symbol} {self.timestamp}: O={self.open_price} H={self.high_price} L={self.low_price} C={self.close_price} V={self.volume}"
    
    def __repr__(self) -> str:
        """Developer representation."""
        return f"MarketDataPoint(symbol={self.symbol!r}, timestamp={self.timestamp!r}, OHLCV=({self.open_price}, {self.high_price}, {self.low_price}, {self.close_price}, {self.volume}))"


# Convenience functions
def create_market_data_point(
    symbol: str,
    timestamp: datetime,
    open_price: float,
    high_price: float,
    low_price: float,
    close_price: float,
    volume: int
) -> MarketDataPoint:
    """
    Create MarketDataPoint from basic types.
    
    Args:
        symbol: Symbol string
        timestamp: Timestamp
        open_price: Open price as float
        high_price: High price as float
        low_price: Low price as float
        close_price: Close price as float
        volume: Volume as integer
        
    Returns:
        MarketDataPoint instance
    """
    return MarketDataPoint(
        symbol=Symbol(symbol),
        timestamp=timestamp,
        open_price=Price.from_float(open_price),
        high_price=Price.from_float(high_price),
        low_price=Price.from_float(low_price),
        close_price=Price.from_float(close_price),
        volume=Volume(volume)
    )

