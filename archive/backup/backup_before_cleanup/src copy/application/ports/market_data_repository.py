#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Market Data Repository Port

This module defines the abstract interface for market data access.
NO implementation details - only the contract for data operations.

SEPARATION OF CONCERNS:
- Application layer defines WHAT data operations are needed
- Adapter layer implements HOW data is accessed (DuckDB, files, APIs, etc.)
- Domain layer remains pure with no data access concerns
"""

from abc import ABC, abstractmethod
from typing import List, Optional, Dict
from datetime import datetime

from src.domain.value_objects.market_data.symbol import Symbol
from src.domain.value_objects.portfolio.price import Price
from src.domain.value_objects.market_data.market_data_point import MarketDataPoint


class MarketDataRepository(ABC):
    """
    Abstract repository interface for market data access.
    
    This port defines the contract for market data retrieval without
    specifying implementation details (database type, file format, etc.).
    """
    
    @abstractmethod
    def get_latest_price(self, symbol: Symbol) -> Optional[Price]:
        """
        Get latest price for symbol.
        
        Args:
            symbol: Trading symbol
            
        Returns:
            Latest price or None if not available
        """
        pass
    
    @abstractmethod
    def get_historical_data(self, symbol: Symbol, 
                          start_date: datetime, 
                          end_date: datetime) -> List[MarketDataPoint]:
        """
        Get historical market data for symbol within date range.
        
        Args:
            symbol: Trading symbol
            start_date: Start date for data
            end_date: End date for data
            
        Returns:
            List of market data points in chronological order
        """
        pass
    
    @abstractmethod
    def get_latest_bars(self, symbol: Symbol, count: int = 1) -> List[MarketDataPoint]:
        """
        Get latest N bars for symbol.
        
        Args:
            symbol: Trading symbol
            count: Number of bars to retrieve
            
        Returns:
            List of latest market data points in chronological order
        """
        pass
    
    @abstractmethod
    def get_latest_bar_values(self, symbol: Symbol, field: str, count: int = 1) -> List[float]:
        """
        Get latest N values for specific field.
        
        Args:
            symbol: Trading symbol
            field: Field name (open, high, low, close, volume)
            count: Number of values to retrieve
            
        Returns:
            List of field values in chronological order
        """
        pass
    
    @abstractmethod
    def get_available_symbols(self) -> List[Symbol]:
        """
        Get all available symbols in the data source.
        
        Returns:
            List of available trading symbols
        """
        pass
    
    @abstractmethod
    def get_date_range(self, symbol: Symbol) -> Optional[tuple[datetime, datetime]]:
        """
        Get available date range for symbol.
        
        Args:
            symbol: Trading symbol
            
        Returns:
            Tuple of (start_date, end_date) or None if no data
        """
        pass
    
    @abstractmethod
    def symbol_exists(self, symbol: Symbol) -> bool:
        """
        Check if symbol exists in data source.
        
        Args:
            symbol: Trading symbol to check
            
        Returns:
            True if symbol exists, False otherwise
        """
        pass
    
    @abstractmethod
    def get_market_data_for_symbols(self, symbols: List[Symbol],
                                  start_date: datetime,
                                  end_date: datetime) -> Dict[str, List[MarketDataPoint]]:
        """
        Get historical data for multiple symbols.
        
        Args:
            symbols: List of trading symbols
            start_date: Start date for data
            end_date: End date for data
            
        Returns:
            Dictionary mapping symbol strings to lists of market data points
        """
        pass
    
    @abstractmethod
    def get_latest_prices_for_symbols(self, symbols: List[Symbol]) -> Dict[str, Price]:
        """
        Get latest prices for multiple symbols.
        
        Args:
            symbols: List of trading symbols
            
        Returns:
            Dictionary mapping symbol strings to latest prices
        """
        pass