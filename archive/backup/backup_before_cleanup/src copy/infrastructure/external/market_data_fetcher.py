#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Market data fetching with repository pattern."""

from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import pandas as pd
from ..core.repository import MarketDataRepository
from ..domain.exceptions import DatabaseError
from .query_builder import (
    QueryBuilder, QueryExecutor, MarketDataQuery,
    TimeFrame, QueryOptions
)
from .query_objects import (
    TimeSeriesOptions, VolumeAnalysisOptions
)
import logging

logger = logging.getLogger(__name__)

class MarketDataFetcher:
    """
    Encapsulates market data fetching logic using query builders.
    Supports efficient loading of bar data with query optimization.
    """
    def __init__(
        self,
        market_data_repo: MarketDataRepository,
        query_builder: Optional[QueryBuilder] = None,
        query_executor: Optional[QueryExecutor] = None
    ):
        """
        Initialize with repository and query components.

        Args:
            market_data_repo: Repository for market data access
            query_builder: Optional query builder (defaults to DuckDB)
            query_executor: Optional query executor (defaults to DuckDB)
        """
        self.market_data_repo = market_data_repo
        
        # Set up query components
        if query_builder is None:
            from ..database.duckdb_query import DuckDBQueryBuilder
            query_builder = DuckDBQueryBuilder()
            
        if query_executor is None and hasattr(market_data_repo, 'conn'):
            from ..database.duckdb_query import DuckDBQueryExecutor
            query_executor = DuckDBQueryExecutor(market_data_repo.conn)
            
        self.query_builder = query_builder
        self.query_executor = query_executor
        self._bars_cache = {}  # Cache for query results
        
    def get_bars(
        self,
        symbols: List[str],
        start_date: str,
        end_date: str,
        timeframe: Optional[TimeFrame] = None,
        fallback_handler=None
    ) -> pd.DataFrame:
        """
        Get OHLCV bars for symbols in date range.
        
        Args:
            symbols: List of symbol strings
            start_date: ISO format date string (YYYY-MM-DD)
            end_date: ISO format date string (YYYY-MM-DD)
            timeframe: Optional time aggregation frame
            fallback_handler: Optional callable for fallback data loading

        Returns:
            DataFrame with columns [timestamp, symbol, open, high, low, close, volume]
        """
        cache_key = (
            f"{','.join(sorted(symbols))}_{start_date}_{end_date}"
            f"_{timeframe.value if timeframe else 'raw'}"
        )
        
        # Return cached data if available
        if cache_key in self._bars_cache:
            return self._bars_cache[cache_key]

        try:
            # Build and execute query
            # Ensure full-day coverage when date strings are provided
            start_dt = f"{start_date} 00:00:00" if len(start_date) == 10 else start_date
            end_dt = f"{end_date} 23:59:59" if len(end_date) == 10 else end_date
            query = (MarketDataQuery(self.query_builder, self.query_executor)
                    .for_symbols(symbols)
                    .between_dates(start_dt, end_dt))
                    
            if timeframe:
                query = query.at_timeframe(timeframe)
                
            result = query.execute()
            data = result.data
            
            if data.empty:
                # Fallback to repository API
                rows = []
                for sym in symbols:
                    try:
                        rng = self.market_data_repo.get_data_range(sym, datetime.fromisoformat(start_dt), datetime.fromisoformat(end_dt))
                        rows.extend(rng)
                    except Exception:
                        continue
                data = pd.DataFrame(rows) if rows else pd.DataFrame()
                if data.empty:
                    raise ValueError(f"No data found for symbols {symbols}")

            # Normalize columns and deterministic ordering per symbol (latest first)
            data = data[['timestamp','symbol','open','high','low','close','volume']]
            data = data.sort_values(['symbol', 'timestamp'], ascending=[True, False]).reset_index(drop=True)
            self._bars_cache[cache_key] = data
            
            return data

        except DatabaseError as e:
            logger.error(f"Query execution failed: {str(e)}")
            # Prefer provided fallback
            if fallback_handler:
                logger.info(f"Using fallback handler for {symbols}")
                return fallback_handler(symbols, start_date, end_date)
            # Built-in fallback using duckdb_manager
            try:
                from ..database.duckdb_manager import mount_data, query_data
                try:
                    mount_data()
                except Exception:
                    pass
                frames = []
                for sym in symbols:
                    sql = (
                        f"SELECT timestamp, '{sym}' as symbol, open, high, low, close, volume "
                        f"FROM \"{sym}\" WHERE timestamp BETWEEN '{start_date}' AND '{end_date}' "
                        f"ORDER BY timestamp"
                    )
                    try:
                        df = query_data(sql)
                        frames.append(df)
                    except Exception:
                        continue
                data = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()
                if data.empty:
                    raise
                self._bars_cache[cache_key] = data
                return data
            except Exception:
                raise

    def get_latest_price(self, symbol: str) -> Optional[Dict[str, Any]]:
        """
        Get most recent price for symbol.
        
        Args:
            symbol: Symbol string

        Returns:
            Dictionary with latest price data or None if not found
        """
        try:
            # Use query builder for latest price
            query = (MarketDataQuery(self.query_builder, self.query_executor)
                    .for_symbols([symbol])
                    .select(['symbol', 'timestamp', 'open', 'high', 'low', 'close', 'volume'])
                    .with_options(QueryOptions(fill_missing=False)))
                    
            result = query.execute()
            if result.data.empty:
                # Repo fallback
                price = None
                try:
                    price = self.market_data_repo.get_latest_price(symbol)
                except Exception:
                    price = None
                if price is None:
                    return None
                return {
                    'symbol': symbol,
                    'timestamp': None,
                    'open': price,
                    'high': price,
                    'low': price,
                    'close': price,
                    'volume': 0
                }
            
            # Get latest row
            latest = result.data.iloc[-1].to_dict()
            return latest
            
        except DatabaseError as e:
            logger.error(f"Failed to get latest price for {symbol}: {str(e)}")
            # Fallback to direct query
            try:
                from ..database.duckdb_manager import mount_data, query_data
                try:
                    mount_data()
                except Exception:
                    pass
                sql = (
                    f"SELECT '{symbol}' as symbol, timestamp, open, high, low, close, volume FROM \"{symbol}\" "
                    f"ORDER BY timestamp DESC LIMIT 1"
                )
                df = query_data(sql)
                if df.empty:
                    return None
                return df.iloc[-1].to_dict()
            except Exception:
                return None
            
    def get_time_series(
        self,
        symbols: List[str],
        days: int = 30,
        timeframe: TimeFrame = TimeFrame.DAY,
        options: Optional[TimeSeriesOptions] = None
    ) -> pd.DataFrame:
        """
        Get time series data with analysis options.
        
        Args:
            symbols: List of symbols
            days: Lookback period in days
            timeframe: Time aggregation frame
            options: Time series processing options
            
        Returns:
            DataFrame with processed time series data
        """
        from .query_objects import TimeSeriesQuery
        
        query = TimeSeriesQuery(
            self.query_builder,
            symbols,
            timeframe=timeframe,
            options=options
        )
        
        # Set date range
        end = datetime.now()
        start = end - timedelta(days=days)
        
        return query.between_dates(start, end).execute()
        
    def get_volume_analysis(
        self,
        symbol: str,
        days: int = 20,
        options: Optional[VolumeAnalysisOptions] = None
    ) -> Dict[str, Any]:
        """
        Get volume-based analysis for symbol.
        
        Args:
            symbol: Symbol to analyze
            days: Lookback period in days
            options: Volume analysis options
            
        Returns:
            Dictionary with volume analysis metrics
        """
        from .query_objects import VolumeAnalysisQuery
        
        query = VolumeAnalysisQuery(
            self.query_builder,
            symbol,
            options=options
        )
        
        return query.for_days(days).execute()

    def clear_cache(self):
        """Clear the query results cache."""
        self._bars_cache = {}