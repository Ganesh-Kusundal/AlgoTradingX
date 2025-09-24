#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Market Data Application Service

Application-level service that orchestrates market data operations using Clean Architecture.
This service coordinates between the domain layer and infrastructure adapters through ports.
"""

from typing import List, Optional, Dict, Any, Union
import pandas as pd
from datetime import date
import logging

from ..ports.market_data_port import MarketDataPort, MarketDataQueryPort, MarketDataCachePort
from ...domain.value_objects.market_data.symbol import Symbol, SymbolList
from ...domain.value_objects.trading.date_range import DateRange
from ...domain.exceptions import DataAccessError, SymbolNotFoundError

logger = logging.getLogger(__name__)


class MarketDataService:
    """
    Application service for market data operations.
    
    This service provides a clean interface for the application layer to access
    market data while abstracting away the underlying storage implementation.
    It coordinates between domain objects and infrastructure adapters.
    """
    
    def __init__(
        self,
        market_data_port: MarketDataPort,
        query_port: Optional[MarketDataQueryPort] = None,
        cache_port: Optional[MarketDataCachePort] = None
    ):
        """
        Initialize market data service with dependency injection.
        
        Args:
            market_data_port: Port for basic market data operations
            query_port: Optional port for complex queries
            cache_port: Optional port for caching operations
        """
        self._market_data_port = market_data_port
        self._query_port = query_port
        self._cache_port = cache_port
        
        logger.info("MarketDataService initialized with injected dependencies")
    
    def get_symbol_data(
        self,
        symbol: Union[str, Symbol],
        start_date: Optional[Union[str, date]] = None,
        end_date: Optional[Union[str, date]] = None,
        limit: Optional[int] = None
    ) -> pd.DataFrame:
        """
        Retrieve OHLCV data for a specific symbol.
        
        Args:
            symbol: Trading symbol (string or Symbol object)
            start_date: Optional start date filter
            end_date: Optional end date filter
            limit: Optional limit on number of records
            
        Returns:
            DataFrame with OHLCV data sorted by timestamp
            
        Raises:
            SymbolNotFoundError: If symbol doesn't exist
            DataAccessError: If data retrieval fails
        """
        # Convert to domain objects
        symbol_obj = Symbol(symbol) if isinstance(symbol, str) else symbol
        
        date_range = None
        if start_date and end_date:
            date_range = self._create_date_range(start_date, end_date)
        
        # Check cache first if available
        if self._cache_port:
            cache_key = self._create_cache_key("symbol_data", symbol_obj.value, date_range, limit)
            cached_data = self._cache_port.get_cached_data(cache_key)
            if cached_data is not None:
                logger.debug(f"Returning cached data for {symbol_obj.value}")
                return cached_data
        
        try:
            # Delegate to port
            df = self._market_data_port.get_symbol_data(symbol_obj, date_range, limit)
            
            # Cache the result if caching is available
            if self._cache_port and not df.empty:
                cache_key = self._create_cache_key("symbol_data", symbol_obj.value, date_range, limit)
                self._cache_port.cache_data(cache_key, df)
            
            logger.debug(f"Retrieved {len(df):,} records for {symbol_obj.value}")
            return df
            
        except Exception as e:
            logger.error(f"Failed to get data for symbol {symbol_obj.value}: {e}")
            raise DataAccessError(f"Failed to retrieve data for {symbol_obj.value}") from e
    
    def get_symbols_data(
        self,
        symbols: List[Union[str, Symbol]],
        start_date: Optional[Union[str, date]] = None,
        end_date: Optional[Union[str, date]] = None
    ) -> pd.DataFrame:
        """
        Retrieve OHLCV data for multiple symbols.
        
        Args:
            symbols: List of trading symbols
            start_date: Optional start date filter
            end_date: Optional end date filter
            
        Returns:
            DataFrame with OHLCV data for all symbols
            
        Raises:
            DataAccessError: If data retrieval fails
        """
        # Convert to domain objects
        symbol_list = SymbolList([Symbol(s) if isinstance(s, str) else s for s in symbols])
        
        date_range = None
        if start_date and end_date:
            date_range = self._create_date_range(start_date, end_date)
        
        try:
            df = self._market_data_port.get_symbols_data(list(symbol_list), date_range)
            logger.debug(f"Retrieved {len(df):,} records for {len(symbol_list)} symbols")
            return df
            
        except Exception as e:
            logger.error(f"Failed to get data for multiple symbols: {e}")
            raise DataAccessError("Failed to retrieve data for multiple symbols") from e
    
    def get_available_symbols(self) -> List[str]:
        """
        Get list of all available trading symbols.
        
        Returns:
            List of available symbol strings
            
        Raises:
            DataAccessError: If symbol list retrieval fails
        """
        try:
            symbols = self._market_data_port.get_available_symbols()
            symbol_strings = [symbol.value for symbol in symbols]
            logger.debug(f"Retrieved {len(symbol_strings)} available symbols")
            return symbol_strings
            
        except Exception as e:
            logger.error(f"Failed to get available symbols: {e}")
            raise DataAccessError("Failed to retrieve available symbols") from e
    
    def get_available_dates(self) -> List[str]:
        """
        Get list of all available trading dates.
        
        Returns:
            List of available dates in YYYY-MM-DD format
            
        Raises:
            DataAccessError: If date list retrieval fails
        """
        try:
            dates = self._market_data_port.get_available_dates()
            date_strings = [d.isoformat() for d in dates]
            logger.debug(f"Retrieved {len(date_strings)} available dates")
            return date_strings
            
        except Exception as e:
            logger.error(f"Failed to get available dates: {e}")
            raise DataAccessError("Failed to retrieve available dates") from e
    
    def get_latest_data(self, symbol: Union[str, Symbol], limit: int = 100) -> pd.DataFrame:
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
        symbol_obj = Symbol(symbol) if isinstance(symbol, str) else symbol
        
        try:
            df = self._market_data_port.get_latest_data(symbol_obj, limit)
            logger.debug(f"Retrieved {len(df):,} latest records for {symbol_obj.value}")
            return df
            
        except Exception as e:
            logger.error(f"Failed to get latest data for {symbol_obj.value}: {e}")
            raise DataAccessError(f"Failed to retrieve latest data for {symbol_obj.value}") from e
    
    def get_market_summary(
        self,
        start_date: Optional[Union[str, date]] = None,
        end_date: Optional[Union[str, date]] = None,
        symbols: Optional[List[Union[str, Symbol]]] = None
    ) -> pd.DataFrame:
        """
        Get market summary statistics.
        
        Args:
            start_date: Optional start date filter
            end_date: Optional end date filter
            symbols: Optional symbol filter
            
        Returns:
            DataFrame with summary statistics per symbol
            
        Raises:
            DataAccessError: If summary retrieval fails
        """
        if not self._query_port:
            raise DataAccessError("Query operations not available (no query port configured)")
        
        try:
            date_range = None
            if start_date and end_date:
                date_range = self._create_date_range(start_date, end_date)
            
            symbol_list = None
            if symbols:
                symbol_list = [Symbol(s) if isinstance(s, str) else s for s in symbols]
            
            df = self._query_port.get_market_summary(date_range, symbol_list)
            logger.debug(f"Retrieved market summary with {len(df):,} records")
            return df
            
        except Exception as e:
            logger.error(f"Failed to get market summary: {e}")
            raise DataAccessError("Failed to retrieve market summary") from e
    
    def create_daily_ohlcv(
        self,
        symbols: Optional[List[Union[str, Symbol]]] = None,
        start_date: Optional[Union[str, date]] = None,
        end_date: Optional[Union[str, date]] = None
    ) -> pd.DataFrame:
        """
        Aggregate intraday data to daily OHLCV bars.
        
        Args:
            symbols: Optional list of symbols
            start_date: Optional start date filter
            end_date: Optional end date filter
            
        Returns:
            DataFrame with daily OHLCV data
            
        Raises:
            DataAccessError: If aggregation fails
        """
        if not self._query_port:
            raise DataAccessError("Query operations not available (no query port configured)")
        
        try:
            date_range = None
            if start_date and end_date:
                date_range = self._create_date_range(start_date, end_date)
            
            symbol_list = None
            if symbols:
                symbol_list = [Symbol(s) if isinstance(s, str) else s for s in symbols]
            
            df = self._query_port.create_daily_ohlcv(symbol_list, date_range)
            logger.debug(f"Created daily OHLCV with {len(df):,} records")
            return df
            
        except Exception as e:
            logger.error(f"Failed to create daily OHLCV: {e}")
            raise DataAccessError("Failed to create daily OHLCV") from e
    
    def get_scanner_data(
        self,
        symbol: Union[str, Symbol],
        lookback_periods: int = 50,
        end_date: Optional[Union[str, date]] = None
    ) -> pd.DataFrame:
        """
        Get data optimized for scanner operations.
        
        Args:
            symbol: Trading symbol
            lookback_periods: Number of periods to look back
            end_date: End date (defaults to latest available)
            
        Returns:
            DataFrame with OHLCV data suitable for scanning
            
        Raises:
            SymbolNotFoundError: If symbol doesn't exist
            DataAccessError: If data retrieval fails
        """
        if not self._query_port:
            # Fallback to basic port with date range calculation
            return self._get_scanner_data_fallback(symbol, lookback_periods, end_date)
        
        symbol_obj = Symbol(symbol) if isinstance(symbol, str) else symbol
        
        end_date_obj = None
        if end_date:
            if isinstance(end_date, str):
                from datetime import datetime
                end_date_obj = datetime.strptime(end_date, '%Y-%m-%d').date()
            else:
                end_date_obj = end_date
        
        try:
            df = self._query_port.get_scanner_data(symbol_obj, lookback_periods, end_date_obj)
            logger.debug(f"Retrieved {len(df):,} scanner records for {symbol_obj.value}")
            return df
            
        except Exception as e:
            logger.error(f"Failed to get scanner data for {symbol_obj.value}: {e}")
            raise DataAccessError(f"Failed to retrieve scanner data for {symbol_obj.value}") from e
    
    def execute_custom_query(self, query: str, params: Optional[Dict[str, Any]] = None) -> pd.DataFrame:
        """
        Execute a custom query on market data.
        
        Args:
            query: SQL query string
            params: Optional query parameters
            
        Returns:
            DataFrame with query results
            
        Raises:
            DataAccessError: If query execution fails
        """
        try:
            df = self._market_data_port.execute_custom_query(query, params)
            logger.debug(f"Executed custom query, returned {len(df):,} records")
            return df
            
        except Exception as e:
            logger.error(f"Failed to execute custom query: {e}")
            raise DataAccessError("Failed to execute custom query") from e
    
    def health_check(self) -> Dict[str, Any]:
        """
        Perform comprehensive health check.
        
        Returns:
            Dictionary with health status for all components
        """
        try:
            # Check main port
            main_health = self._market_data_port.health_check()
            
            health_status = {
                'market_data_port': main_health,
                'query_port_available': self._query_port is not None,
                'cache_port_available': self._cache_port is not None
            }
            
            # Check query port if available
            if self._query_port and hasattr(self._query_port, 'health_check'):
                health_status['query_port'] = self._query_port.health_check()
            
            # Check cache port if available
            if self._cache_port:
                health_status['cache_stats'] = self._cache_port.get_cache_stats()
            
            # Overall status
            overall_status = 'healthy'
            if main_health.get('status') != 'healthy':
                overall_status = 'degraded'
            
            health_status['overall_status'] = overall_status
            
            return health_status
            
        except Exception as e:
            logger.error(f"Health check failed: {e}")
            return {
                'overall_status': 'unhealthy',
                'error': str(e)
            }
    
    def clear_cache(self) -> None:
        """Clear all cached data if caching is available."""
        if self._cache_port:
            self._cache_port.invalidate_cache()
            logger.info("Cleared market data cache")
        else:
            logger.debug("No cache port available to clear")
    
    def _create_date_range(self, start_date: Union[str, date], end_date: Union[str, date]) -> DateRange:
        """Create DateRange from various input types."""
        if isinstance(start_date, str) and isinstance(end_date, str):
            return DateRange.from_strings(start_date, end_date)
        elif isinstance(start_date, date) and isinstance(end_date, date):
            return DateRange(start_date, end_date)
        else:
            # Mixed types - convert to dates first
            from datetime import datetime
            if isinstance(start_date, str):
                start_date = datetime.strptime(start_date, '%Y-%m-%d').date()
            if isinstance(end_date, str):
                end_date = datetime.strptime(end_date, '%Y-%m-%d').date()
            return DateRange(start_date, end_date)
    
    def _create_cache_key(self, operation: str, *args) -> str:
        """Create cache key from operation and arguments."""
        key_parts = [operation] + [str(arg) for arg in args if arg is not None]
        return ":".join(key_parts)
    
    def _get_scanner_data_fallback(
        self,
        symbol: Union[str, Symbol],
        lookback_periods: int,
        end_date: Optional[Union[str, date]]
    ) -> pd.DataFrame:
        """Fallback implementation for scanner data when query port is not available."""
        symbol_obj = Symbol(symbol) if isinstance(symbol, str) else symbol
        
        # Get latest data and use that to determine date range
        if not end_date:
            latest_df = self.get_latest_data(symbol_obj, limit=1)
            if latest_df.empty:
                return pd.DataFrame()
            end_date = latest_df['date'].max().date() if 'date' in latest_df.columns else None
        
        if end_date:
            # Estimate start date based on lookback periods
            # Assuming ~75 periods per trading day for 5-minute data
            from datetime import timedelta
            if isinstance(end_date, str):
                from datetime import datetime
                end_date = datetime.strptime(end_date, '%Y-%m-%d').date()
            
            lookback_days = max(1, lookback_periods // 75 + 1)
            start_date = end_date - timedelta(days=lookback_days)
            
            df = self.get_symbol_data(symbol_obj, start_date, end_date)
            
            # Return only the requested number of periods
            if len(df) > lookback_periods:
                df = df.tail(lookback_periods).reset_index(drop=True)
            
            return df
        
        return pd.DataFrame()





