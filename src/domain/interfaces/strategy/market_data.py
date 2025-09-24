#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Market Data Domain Value Objects

Pure domain representations of market data for strategy consumption.
Canonical implementation replacing duplicate Bar/Tick classes.
"""

from dataclasses import dataclass
from typing import Optional, Dict, Any
from decimal import Decimal

from src.domain.value_objects.market_data.symbol import Symbol
from src.domain.value_objects.portfolio.price import Price
from src.domain.value_objects.market_data.timestamp import Timestamp


@dataclass(frozen=True)
class Bar:
    """
    Immutable OHLCV bar data value object.
    
    Canonical implementation for all strategy bar data consumption.
    """
    
    symbol: Symbol
    timestamp: Timestamp
    
    # OHLC prices
    open_price: Price
    high_price: Price
    low_price: Price
    close_price: Price
    
    # Volume data
    volume: int = 0
    
    # Additional market data
    vwap: Optional[Price] = None  # Volume Weighted Average Price
    trades_count: Optional[int] = None
    
    # Metadata
    timeframe: str = "1m"  # e.g., "1m", "5m", "1h", "1d"
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        """Validate bar data on creation."""
        if self.volume < 0:
            raise ValueError("Volume cannot be negative")
        
        # Validate OHLC relationships
        if not (self.low_price.value <= self.open_price.value <= self.high_price.value):
            raise ValueError("Invalid OHLC: open price not within high-low range")
        
        if not (self.low_price.value <= self.close_price.value <= self.high_price.value):
            raise ValueError("Invalid OHLC: close price not within high-low range")
        
        if self.low_price.value > self.high_price.value:
            raise ValueError("Invalid OHLC: low price cannot be higher than high price")
        
        # Set default empty metadata
        if self.metadata is None:
            object.__setattr__(self, 'metadata', {})
    
    def get_typical_price(self) -> Price:
        """Calculate typical price (HLC/3)."""
        typical = (self.high_price.value + self.low_price.value + self.close_price.value) / Decimal('3')
        return Price(value=typical)
    
    def get_median_price(self) -> Price:
        """Calculate median price (HL/2)."""
        median = (self.high_price.value + self.low_price.value) / Decimal('2')
        return Price(value=median)
    
    def get_weighted_close(self) -> Price:
        """Calculate weighted close (OHLC/4)."""
        weighted = (self.open_price.value + self.high_price.value + 
                   self.low_price.value + self.close_price.value) / Decimal('4')
        return Price(value=weighted)
    
    def get_price_range(self) -> Decimal:
        """Get high-low price range."""
        return self.high_price.value - self.low_price.value
    
    def get_body_size(self) -> Decimal:
        """Get candlestick body size (abs(close - open))."""
        return abs(self.close_price.value - self.open_price.value)
    
    def is_bullish(self) -> bool:
        """Check if bar is bullish (close > open)."""
        return self.close_price.value > self.open_price.value
    
    def is_bearish(self) -> bool:
        """Check if bar is bearish (close < open)."""
        return self.close_price.value < self.open_price.value
    
    def is_doji(self, threshold: Decimal = Decimal('0.001')) -> bool:
        """Check if bar is doji (small body relative to range)."""
        if self.get_price_range() == 0:
            return True
        
        body_ratio = self.get_body_size() / self.get_price_range()
        return body_ratio <= threshold
    
    def has_significant_volume(self, min_volume: int = 1000) -> bool:
        """Check if bar has significant volume."""
        return self.volume >= min_volume


@dataclass(frozen=True)
class Tick:
    """
    Immutable tick data value object.
    
    Represents individual trade or quote data.
    """
    
    symbol: Symbol
    timestamp: Timestamp
    
    # Price information
    price: Price
    size: int = 0  # Trade size or bid/ask size
    
    # Tick type
    tick_type: str = "TRADE"  # TRADE, BID, ASK
    
    # Market data
    bid_price: Optional[Price] = None
    ask_price: Optional[Price] = None
    bid_size: Optional[int] = None
    ask_size: Optional[int] = None
    
    # Metadata
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        """Validate tick data on creation."""
        if self.size < 0:
            raise ValueError("Tick size cannot be negative")
        
        # Set default empty metadata
        if self.metadata is None:
            object.__setattr__(self, 'metadata', {})
    
    def is_trade(self) -> bool:
        """Check if this is a trade tick."""
        return self.tick_type == "TRADE"
    
    def is_quote(self) -> bool:
        """Check if this is a quote tick."""
        return self.tick_type in ["BID", "ASK"]
    
    def get_spread(self) -> Optional[Decimal]:
        """Get bid-ask spread if quote data is available."""
        if self.bid_price is not None and self.ask_price is not None:
            return self.ask_price.value - self.bid_price.value
        return None
    
    def get_mid_price(self) -> Optional[Price]:
        """Get mid price if bid/ask are available."""
        if self.bid_price is not None and self.ask_price is not None:
            mid = (self.bid_price.value + self.ask_price.value) / Decimal('2')
            return Price(value=mid)
        return None

