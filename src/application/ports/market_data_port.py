#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Market Data Port Interface

Defines the contract for market data access following Clean Architecture principles.
This port abstracts away the underlying data storage implementation (DuckDB, Hive, etc.)
and provides a clean interface for the application layer.
"""

from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any
import pandas as pd
from datetime import date

from ...domain.value_objects.market_data.symbol import Symbol
from ...domain.value_objects.trading.date_range import DateRange
from ...domain.value_objects.market_data.market_data_point import MarketDataPoint


class MarketDataPort(ABC):
    """
    Port interface for market data operations.
    
    This interface defines all market data access patterns needed by the application.
    Implementations should handle the specific data storage technology (DuckDB, etc.)
    while maintaining consistent behavior across different adapters.
    """

    @abstractmethod
    def get_symbol_data(
        self,
        symbol: Symbol,
        date_range: Optional[DateRange] = None,
        limit: Optional[int] = None
    ) -> pd.DataFrame:
        """
        Retrieve OHLCV data for a specific symbol.
        
        Args:
            symbol: Trading symbol to retrieve data for
            date_range: Optional date range filter
            limit: Optional limit on number of records
            
        Returns:
            DataFrame with OHLCV data sorted by timestamp
            
        Raises:
            SymbolNotFoundError: If symbol doesn't exist
            DataAccessError: If data retrieval fails
        """
        pass

    @abstractmethod
    def get_symbols_data(
        self,
        symbols: List[Symbol],
        date_range: Optional[DateRange] = None
    ) -> pd.DataFrame:
        """
        Retrieve OHLCV data for multiple symbols.
        
        Args:
            symbols: List of trading symbols
            date_range: Optional date range filter
            
        Returns:
            DataFrame with OHLCV data for all symbols
            
        Raises:
            DataAccessError: If data retrieval fails
        """
        pass

    @abstractmethod
    def get_available_symbols(self) -> List[Symbol]:
        """
        Get list of all available trading symbols.
        
        Returns:
            List of available symbols
            
        Raises:
            DataAccessError: If symbol list retrieval fails
        """
        pass

    @abstractmethod
    def get_available_dates(self) -> List[date]:
        """
        Get list of all available trading dates.
        
        Returns:
            List of available dates sorted chronologically
            
        Raises:
            DataAccessError: If date list retrieval fails
        """
        pass

    @abstractmethod
    def get_latest_data(
        self,
        symbol: Symbol,
        limit: int = 100
    ) -> pd.DataFrame:
        """
        Get the most recent data for a symbol.
        
        Args:
            symbol: Trading symbol
            limit: Number of recent records to return
            
        Returns:
            DataFrame with latest OHLCV data
            
        Raises:
            SymbolNotFoundError: If symbol doesn't exist
            DataAccessError: If data retrieval fails
        """
        pass

    @abstractmethod
    def execute_custom_query(self, query: str, params: Optional[Dict[str, Any]] = None) -> pd.DataFrame:
        """
        Execute a custom query on market data.
        
        Args:
            query: SQL query string
            params: Optional query parameters
            
        Returns:
            DataFrame with query results
            
        Raises:
            QueryExecutionError: If query execution fails
            InvalidQueryError: If query is malformed
        """
        pass

    @abstractmethod
    def health_check(self) -> Dict[str, Any]:
        """
        Perform health check on the data source.
        
        Returns:
            Dictionary with health status and metrics
        """
        pass


class MarketDataQueryPort(ABC):
    """
    Port interface for complex market data queries.
    
    Separates complex analytical queries from basic CRUD operations
    following the Interface Segregation Principle.
    """

    @abstractmethod
    def get_market_summary(
        self,
        date_range: Optional[DateRange] = None,
        symbols: Optional[List[Symbol]] = None
    ) -> pd.DataFrame:
        """
        Get market summary statistics.
        
        Args:
            date_range: Optional date range filter
            symbols: Optional symbol filter
            
        Returns:
            DataFrame with summary statistics per symbol
        """
        pass

    @abstractmethod
    def create_daily_ohlcv(
        self,
        symbols: Optional[List[Symbol]] = None,
        date_range: Optional[DateRange] = None
    ) -> pd.DataFrame:
        """
        Aggregate intraday data to daily OHLCV bars.
        
        Args:
            symbols: Optional list of symbols
            date_range: Optional date range filter
            
        Returns:
            DataFrame with daily OHLCV data
        """
        pass

    @abstractmethod
    def get_scanner_data(
        self,
        symbol: Symbol,
        lookback_periods: int = 50,
        end_date: Optional[date] = None
    ) -> pd.DataFrame:
        """
        Get data optimized for scanner operations.
        
        Args:
            symbol: Trading symbol
            lookback_periods: Number of periods to look back
            end_date: End date (defaults to latest available)
            
        Returns:
            DataFrame with OHLCV data suitable for scanning
        """
        pass


class MarketDataCachePort(ABC):
    """
    Port interface for market data caching operations.
    
    Handles caching strategies to improve performance while maintaining
    data consistency and freshness.
    """

    @abstractmethod
    def get_cached_data(self, cache_key: str) -> Optional[pd.DataFrame]:
        """
        Retrieve data from cache if available and valid.
        
        Args:
            cache_key: Unique cache identifier
            
        Returns:
            Cached DataFrame or None if not available/expired
        """
        pass

    @abstractmethod
    def cache_data(self, cache_key: str, data: pd.DataFrame, ttl_seconds: int = 300) -> None:
        """
        Store data in cache with expiration.
        
        Args:
            cache_key: Unique cache identifier
            data: DataFrame to cache
            ttl_seconds: Time to live in seconds
        """
        pass

    @abstractmethod
    def invalidate_cache(self, pattern: Optional[str] = None) -> None:
        """
        Invalidate cached data.
        
        Args:
            pattern: Optional pattern to match cache keys (None = clear all)
        """
        pass

    @abstractmethod
    def get_cache_stats(self) -> Dict[str, Any]:
        """
        Get cache performance statistics.
        
        Returns:
            Dictionary with cache metrics (hit rate, size, etc.)
        """
        pass