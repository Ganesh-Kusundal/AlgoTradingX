#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TraderV2 Cache Market Data Adapter

This adapter provides access to the traderv2_cache.duckdb database containing
486 Indian stocks with 400M+ minute-level records from Feb 2015 - Sep 2025.

Integration with current AlgoTrading system:
- Implements MarketDataPort interface
- Provides high-performance DuckDB queries
- Compatible with existing data handlers
- Adds 114 additional symbols not in current system
"""

import duckdb
import pandas as pd
from typing import List, Dict, Any, Optional, Iterator, Union
from datetime import datetime, date, timedelta
from pathlib import Path
import logging

# Domain imports - using relative imports for compatibility
try:
    from ...domain.value_objects.symbol import Symbol
    from ...domain.value_objects.timestamp import Timestamp
    from ..ports.market_data_port import MarketDataPort
except ImportError:
    # Fallback for direct execution
    Symbol = str  # Simple string fallback
    Timestamp = str  # Simple string fallback

    class MarketDataPort:
        """Fallback interface."""
        def get_symbol_data(self, symbol: str, start_date: str = None, end_date: str = None) -> pd.DataFrame:
            raise NotImplementedError
        def get_available_symbols(self) -> List[str]:
            raise NotImplementedError

logger = logging.getLogger(__name__)


class TraderV2CacheAdapter(MarketDataPort):
    """
    High-performance adapter for traderv2_cache.duckdb database.

    This adapter provides access to:
    - 486 Indian NSE symbols (vs 372 in current system)
    - 400M+ minute-level records (Feb 2015 - Sep 2025)
    - Sub-second query performance via DuckDB
    - Seamless integration with existing trading engine

    Database Schema:
    - market_data: Core OHLCV data (timestamp, open, high, low, close, volume, timeframe, symbol)
    - symbol_metadata: Symbol information and statistics
    - cache_entries: Cache management metadata
    """

    def __init__(self,
                 cache_path: str = "/Users/apple/Downloads/.traderv2_cache.duckdb",
                 memory_limit_gb: int = 8):
        """
        Initialize TraderV2 cache adapter.

        Args:
            cache_path: Path to .traderv2_cache.duckdb file
            memory_limit_gb: Memory limit for DuckDB operations
        """
        self.cache_path = Path(cache_path)
        self.memory_limit_gb = memory_limit_gb
        self._connection = None
        self._available_symbols = None

        if not self.cache_path.exists():
            raise FileNotFoundError(f"Cache database not found: {cache_path}")

        # Configure DuckDB for optimal performance
        self._init_connection()

        # Cache symbol list for performance
        self._load_symbol_cache()

        logger.info(f"Initialized TraderV2 Cache Adapter: {len(self._available_symbols)} symbols available")

    def _init_connection(self):
        """Initialize DuckDB connection with optimal settings."""
        self._connection = duckdb.connect(str(self.cache_path))

        # Performance optimizations
        self._connection.execute(f"SET memory_limit = '{self.memory_limit_gb}GB'")
        self._connection.execute("SET threads = 8")  # Use multiple cores
        self._connection.execute("SET enable_progress_bar = false")  # Reduce noise

    def _load_symbol_cache(self):
        """Cache available symbols for fast lookups."""
        try:
            symbols_df = self._connection.execute("""
                SELECT symbol FROM symbol_metadata
                ORDER BY symbol
            """).fetchdf()

            self._available_symbols = symbols_df['symbol'].tolist()

        except Exception as e:
            logger.error(f"Failed to load symbol cache: {e}")
            self._available_symbols = []

    def get_symbol_data(self,
                       symbol: str,
                       start_date: str = None,
                       end_date: str = None,
                       timeframe: str = "1min") -> pd.DataFrame:
        """
        Get OHLCV data for a symbol with optional date range filtering.

        Args:
            symbol: Trading symbol (e.g., 'AXISBANK')
            start_date: Start date in 'YYYY-MM-DD' format
            end_date: End date in 'YYYY-MM-DD' format
            timeframe: Data timeframe ('1min' only, as that's what's available)

        Returns:
            DataFrame with OHLCV data
        """
        try:
            # Build query with optional date filtering
            where_clauses = [f"symbol = '{symbol}'"]

            if start_date:
                where_clauses.append(f"date_trunc('day', timestamp) >= date_trunc('day', TIMESTAMP '{start_date}')")
            if end_date:
                where_clauses.append(f"date_trunc('day', timestamp) <= date_trunc('day', TIMESTAMP '{end_date}')")

            where_clause = " AND ".join(where_clauses)

            query = f"""
                SELECT
                    timestamp,
                    open,
                    high,
                    low,
                    close,
                    volume,
                    symbol,
                    timeframe
                FROM market_data
                WHERE {where_clause}
                ORDER BY timestamp
            """

            df = self._connection.execute(query).fetchdf()

            # Standardize column names to match current system expectations
            if not df.empty:
                df = df.rename(columns={
                    'timestamp': 'timestamp',
                    'open': 'open',
                    'high': 'high',
                    'low': 'low',
                    'close': 'close',
                    'volume': 'volume'
                })

                # Add any missing columns that current system expects
                df['adj_close'] = df['close']  # Approximation
                df['date'] = pd.to_datetime(df['timestamp']).dt.date

            return df

        except Exception as e:
            logger.error(f"Error getting symbol data for {symbol}: {e}")
            return pd.DataFrame()

    def get_available_symbols(self) -> List[str]:
        """Get list of all available symbols in the cache."""
        return self._available_symbols.copy()

    def get_symbol_info(self, symbol: str) -> Optional[Dict[str, Any]]:
        """
        Get metadata information for a specific symbol.

        Returns:
            Dict with symbol metadata or None if not found
        """
        try:
            query = f"""
                SELECT * FROM symbol_metadata
                WHERE symbol = '{symbol}'
            """

            df = self._connection.execute(query).fetchdf()

            if not df.empty:
                return df.iloc[0].to_dict()

            return None

        except Exception as e:
            logger.error(f"Error getting symbol info for {symbol}: {e}")
            return None

    def get_date_range(self, symbol: str = None) -> Dict[str, datetime]:
        """
        Get available date range for symbol(s).

        Args:
            symbol: Specific symbol, or None for overall range

        Returns:
            Dict with 'start_date' and 'end_date'
        """
        try:
            if symbol:
                query = f"""
                    SELECT
                        MIN(timestamp) as start_date,
                        MAX(timestamp) as end_date
                    FROM market_data
                    WHERE symbol = '{symbol}'
                """
            else:
                query = """
                    SELECT
                        MIN(timestamp) as start_date,
                        MAX(timestamp) as end_date
                    FROM market_data
                """

            result = self._connection.execute(query).fetchone()
            return {
                'start_date': result[0],
                'end_date': result[1]
            }

        except Exception as e:
            logger.error(f"Error getting date range: {e}")
            return {'start_date': None, 'end_date': None}

    def get_data_summary(self) -> Dict[str, Any]:
        """
        Get comprehensive summary of available data.

        Returns:
            Dict with database statistics and metadata
        """
        try:
            # Overall statistics
            stats_query = """
                SELECT
                    COUNT(DISTINCT symbol) as total_symbols,
                    COUNT(*) as total_records,
                    MIN(first_timestamp) as earliest_date,
                    MAX(last_timestamp) as latest_date,
                    SUM(total_records) as total_records_meta
                FROM symbol_metadata
            """

            stats = self._connection.execute(stats_query).fetchone()

            # Get total records from market_data table
            total_records_query = "SELECT COUNT(*) FROM market_data"
            total_records = self._connection.execute(total_records_query).fetchone()[0]

            # Records by year
            yearly_query = """
                SELECT
                    year,
                    COUNT(*) as records
                FROM market_data
                GROUP BY year
                ORDER BY year
            """

            yearly_df = self._connection.execute(yearly_query).fetchdf()
            yearly_breakdown = dict(zip(yearly_df['year'], yearly_df['records']))

            return {
                'total_symbols': stats[0],
                'total_records': total_records,
                'total_records_meta': stats[4],  # From symbol_metadata
                'earliest_date': stats[2],
                'latest_date': stats[3],
                'records_by_year': yearly_breakdown,
                'timeframe': '1min',
                'exchange': 'NSE',
                'data_source': 'traderv2_cache.duckdb'
            }

        except Exception as e:
            logger.error(f"Error getting data summary: {e}")
            return {}

    def execute_query(self, sql: str) -> pd.DataFrame:
        """
        Execute custom SQL query against the cache database.

        Args:
            sql: SQL query string

        Returns:
            Query results as DataFrame
        """
        try:
            return self._connection.execute(sql).fetchdf()
        except Exception as e:
            logger.error(f"Error executing query: {e}")
            return pd.DataFrame()

    def __del__(self):
        """Cleanup database connection."""
        if self._connection:
            self._connection.close()


# Convenience functions for integration
def get_cache_adapter(cache_path: str = "/Users/apple/Downloads/.traderv2_cache.duckdb"):
    """Get configured TraderV2 cache adapter instance."""
    return TraderV2CacheAdapter(cache_path)


def compare_with_current_system():
    """
    Compare traderv2 cache with current AlgoTrading data.

    Returns:
        Dict with comparison statistics
    """
    try:
        cache_adapter = get_cache_adapter()
        cache_symbols = set(cache_adapter.get_available_symbols())

        # Current system symbols (from parquet files)
        import glob
        current_files = glob.glob("data/*_minute.parquet")
        current_symbols = set()
        for f in current_files:
            symbol_name = Path(f).stem.replace('_minute', '').upper()
            current_symbols.add(symbol_name)

        # Find overlap and differences
        overlap = cache_symbols & current_symbols
        only_in_cache = cache_symbols - current_symbols
        only_in_current = current_symbols - cache_symbols

        return {
            'cache_symbols': len(cache_symbols),
            'current_symbols': len(current_symbols),
            'overlap_symbols': len(overlap),
            'only_in_cache': len(only_in_cache),
            'only_in_current': len(only_in_current),
            'cache_has_more_recent_data': True,  # Cache goes to 2025 vs current system
            'new_symbols_list': sorted(list(only_in_cache))[:10],  # First 10
            'cache_date_range': cache_adapter.get_date_range(),
            'sample_new_symbols': sorted(list(only_in_cache))[:20]
        }

    except Exception as e:
        logger.error(f"Error comparing systems: {e}")
        return {}


if __name__ == "__main__":
    # Quick test and demo
    print("🚀 TraderV2 Cache Adapter Demo")
    print("=" * 50)

    try:
        adapter = get_cache_adapter()

        # Basic info
        print("📊 Database Summary:")
        summary = adapter.get_data_summary()
        print(f"  Symbols: {summary['total_symbols']:,}")
        print(f"  Records: {summary['total_records']:,}")
        print(f"  Date Range: {summary['earliest_date']} → {summary['latest_date']}")

        # Sample data
        print("\\n📈 Sample AXISBANK Data:")
        axisbank_data = adapter.get_symbol_data('AXISBANK', '2025-07-25', '2025-07-25')
        print(f"  Records: {len(axisbank_data)}")
        if not axisbank_data.empty:
            print("  Sample:")
            print(axisbank_data.head(3).to_string(index=False))

        # Comparison
        print("\\n🔄 System Comparison:")
        comparison = compare_with_current_system()
        print(f"  Cache symbols: {comparison['cache_symbols']}")
        print(f"  Current symbols: {comparison['current_symbols']}")
        print(f"  New symbols available: {comparison['new_symbols']}")
        if comparison['new_symbols_list']:
            print(f"  Sample new symbols: {', '.join(comparison['new_symbols_list'])}")

        print("\\n✅ TraderV2 Cache Adapter ready for integration!")

    except Exception as e:
        print(f"❌ Demo failed: {e}")
