#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Domain Value Objects Module

Contains all immutable value objects that represent domain concepts.
Value objects encapsulate business rules and provide type safety.
"""

from .market_data.symbol import Symbol, SymbolList, create_symbol, create_symbol_list, is_valid_symbol
from .market_data.timestamp import Timestamp
from .trading.date_range import DateRange, create_date_range, trading_days_in_range
from .trading.percentage import Percentage
from .market_data.market_data_point import (
    Price, 
    Volume, 
    MarketDataPoint, 
    create_market_data_point
)
from .portfolio.money import Money
from .portfolio.price import Price
from .portfolio.quantity import Quantity

# Aliases for compatibility
TradingSymbol = Symbol

__all__ = [
    # Symbol types
    'Symbol',
    'TradingSymbol',  # Alias for Symbol
    'SymbolList', 
    'create_symbol',
    'create_symbol_list',
    'is_valid_symbol',
    
    # Time types
    'Timestamp',
    
    # Date range types
    'DateRange',
    'create_date_range', 
    'trading_days_in_range',
    
    # Trading types
    'Percentage',
    
    # Market data types
    'Price',
    'Volume',
    'MarketDataPoint',
    'create_market_data_point',
    
    # Portfolio types
    'Money',
    'Quantity'
]