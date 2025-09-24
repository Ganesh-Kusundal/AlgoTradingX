#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Hive Partitioned Market Data Adapter

This adapter provides efficient access to the 5-minute Hive-partitioned stock data,
replacing the old minute-level parquet files. It's optimized for analytical queries
and provides significant performance improvements through partition pruning.
"""

import duckdb
import pandas as pd
import glob
from typing import List, Dict, Any, Optional, Iterator, Union
from datetime import datetime, date, timedelta
from pathlib import Path
import logging

# Clean Architecture imports
from ...application.ports.market_data_port import MarketDataPort, MarketDataQueryPort, MarketDataCachePort
from ...domain.value_objects.market_data.symbol import Symbol
from ...domain.value_objects.trading.date_range import DateRange
# Note: Using standard exceptions to avoid tight coupling to custom exception types

logger = logging.getLogger(__name__)

class HiveMarketDataAdapter(MarketDataPort):
    """
    High-performance market data adapter for Hive-partitioned 5-minute OHLCV data.
    
    This adapter provides efficient access to stock data organized in Hive format:
    data_hive_5min/year=YYYY/month=MM/date=YYYY-MM-DD/symbol=SYMBOL/data.parquet
    
    Features:
    - Partition pruning for fast queries
    - Symbol-specific and date-specific data access
    - Automatic caching of frequently accessed data
    - Seamless integration with DuckDB for complex analytics
    """

    def __init__(self, 
                 hive_data_dir: str = "data_hive_5min",
                 memory_db: bool = True,
                 cache_size_mb: int = 512):
        """
        Initialize Hive market data adapter.

        Args:
            hive_data_dir: Path to Hive-partitioned data directory
            memory_db: Use in-memory DuckDB for better performance
            cache_size_mb: Memory cache size in MB
        """
        self.hive_data_dir = Path(hive_data_dir)
        self.memory_db = memory_db
        self.cache_size_mb = cache_size_mb
        self._connection = None
        self._symbol_cache = {}
        self._available_symbols = None
        self._available_dates = None
        self._metadata_loaded = False
        # Allowed years policy: default restrict to 2025 only
        self.allowed_years: Optional[List[int]] = [2025]
        
        if not self.hive_data_dir.exists():
            raise ValueError(f"Hive data directory does not exist: {hive_data_dir}")
        
        logger.info(f"Initialized HiveMarketDataAdapter with data dir: {self.hive_data_dir}")

    def set_allowed_years(self, years: Optional[List[int]]) -> None:
        """Set which years are allowed to be loaded.
        - None means allow all years
        - [] means allow none (will return empty)
        - [2025] means only 2025
        """
        self.allowed_years = years[:] if isinstance(years, list) else years
        # Force metadata refresh with new policy
        self._metadata_loaded = False

    def _get_connection(self) -> duckdb.DuckDBPyConnection:
        """Get or create optimized DuckDB connection."""
        if self._connection is None:
            if self.memory_db:
                self._connection = duckdb.connect(':memory:')
            else:
                db_path = self.hive_data_dir.parent / "hive_trading.db"
                self._connection = duckdb.connect(str(db_path))

            # Install extensions
            self._connection.execute("INSTALL parquet;")
            self._connection.execute("LOAD parquet;")

            # Optimize for analytical workloads
            self._connection.execute(f"SET memory_limit='{self.cache_size_mb}MB';")
            self._connection.execute("SET threads=4;")
            self._connection.execute("SET enable_progress_bar=true;")

            # NOTE: We deliberately avoid creating a global view over all files here
            # because it forces DuckDB to scan a very large number of partitions
            # during metadata queries. Instead, we will read only the necessary
            # file lists per symbol/date on demand for significantly better latency.

        return self._connection

    def _create_hive_views(self):
        """(Deprecated) Creating global views is avoided for performance."""
        # Intentionally no-op; kept for backward compatibility
        return

    def _load_metadata(self):
        """Load metadata about available symbols and dates via filesystem scan."""
        if self._metadata_loaded:
            return

        # Prefer filesystem scan to avoid scanning all Parquet content via SQL
        self._scan_filesystem_metadata()
        logger.info(
            f"Loaded metadata from filesystem: {len(self._available_symbols)} symbols, "
            f"{len(self._available_dates)} trading days"
        )

    def _scan_filesystem_metadata(self):
        """Scan filesystem for available symbols and dates honoring allowed_years policy."""
        patterns: List[str] = []
        if self.allowed_years is None:
            # Allow all years
            patterns.append(str(self.hive_data_dir / "year=*" / "month=*" / "date=*" / "symbol=*"))
        elif len(self.allowed_years) == 0:
            symbol_dirs = []
        else:
            for y in self.allowed_years:
                patterns.append(str(self.hive_data_dir / f"year={y}" / "month=*" / "date=*" / "symbol=*"))
        if patterns:
            symbol_dirs: List[str] = []
            for pat in patterns:
                symbol_dirs.extend(glob.glob(pat))

        symbols = set()
        dates = set()

        for dir_path in symbol_dirs:
            parts = Path(dir_path).parts
            for part in parts:
                if part.startswith('symbol='):
                    symbols.add(part.split('=')[1])
                elif part.startswith('date='):
                    date_str = part.split('=')[1]
                    if self.allowed_years is None:
                        dates.add(date_str)
                    else:
                        try:
                            yr = int(date_str[:4])
                            if yr in self.allowed_years:
                                dates.add(date_str)
                        except Exception:
                            pass

        self._available_symbols = sorted(symbols)
        self._available_dates = sorted(dates)
        self._metadata_loaded = True
        
        logger.info(f"Loaded metadata: years={self.allowed_years if self.allowed_years is not None else 'ALL'}; symbols={len(symbols)}; dates={len(dates)}")

    def health_check(self) -> Dict[str, Any]:
        """Basic health check for the adapter to satisfy the port contract."""
        try:
            self._load_metadata()
            symbols_ok = isinstance(self._available_symbols, list)
            dates_ok = isinstance(self._available_dates, list)
            status = 'healthy' if symbols_ok and dates_ok else 'degraded'
            return {
                'status': status,
                'symbols_available': len(self._available_symbols or []),
                'dates_available': len(self._available_dates or []),
                'hive_data_dir': str(self.hive_data_dir)
            }
        except Exception as e:
            return {
                'status': 'unhealthy',
                'error': str(e),
                'hive_data_dir': str(self.hive_data_dir)
            }

    # ---------- File selection helpers (to avoid scanning whole lake) ----------
    def _find_symbol_files(self, symbol: str, start_date: Optional[Union[str, date]] = None,
                           end_date: Optional[Union[str, date]] = None) -> List[str]:
        """Return list of parquet files for a given symbol and optional date range honoring allowed_years."""
        files: List[str] = []
        if self.allowed_years is None:
            patterns = [str(self.hive_data_dir / "year=*" / "month=*" / "date=*" / f"symbol={symbol}" / "data.parquet")]
        elif len(self.allowed_years) == 0:
            patterns = []
        else:
            patterns = [str(self.hive_data_dir / f"year={y}" / "month=*" / "date=*" / f"symbol={symbol}" / "data.parquet") for y in self.allowed_years]
        for pat in patterns:
            files.extend(glob.glob(pat))

        if not start_date and not end_date:
            return files

        # Filter by date folder to minimize scanning
        def _parse_date_from_path(p: str) -> Optional[date]:
            try:
                for part in Path(p).parts:
                    if part.startswith('date='):
                        date_str = part.split('=')[1]
                        yr = int(date_str[:4])
                        if self.allowed_years is None or yr in self.allowed_years:
                            return datetime.strptime(date_str, '%Y-%m-%d').date()
            except Exception:
                return None
            return None

        start_d = datetime.strptime(start_date, '%Y-%m-%d').date() if isinstance(start_date, str) else start_date
        end_d = datetime.strptime(end_date, '%Y-%m-%d').date() if isinstance(end_date, str) else end_date

        filtered = []
        for f in files:
            d = _parse_date_from_path(f)
            if d is None:
                continue
            if start_d and d < start_d:
                continue
            if end_d and d > end_d:
                continue
            filtered.append(f)

        return filtered

    def _find_date_files(self, target_date: Union[str, date]) -> List[str]:
        """Return list of parquet files for all symbols on a given date honoring allowed_years."""
        date_str = target_date if isinstance(target_date, str) else target_date.strftime('%Y-%m-%d')
        try:
            yr = int(date_str[:4])
        except Exception:
            return []
        # Enforce allowed years policy
        if self.allowed_years is not None and yr not in self.allowed_years:
            return []
            
        # Year and month components for narrower glob
        year = date_str[:4]
        month = date_str[5:7]
        pattern = self.hive_data_dir / f"year={year}" / f"month={month}" / f"date={date_str}" / "symbol=*" / "data.parquet"
        return glob.glob(str(pattern))

    def get_available_symbols(self) -> List[str]:
        """Get list of all available symbols (as strings)."""
        self._load_metadata()
        return self._available_symbols.copy()

    def get_available_dates(self) -> List[str]:
        """Get list of all available trading dates (YYYY-MM-DD)."""
        self._load_metadata()
        return self._available_dates.copy()

    def get_symbol_data(self, 
                       symbol: Union[str, Symbol], 
                       start_date: Optional[Union[str, date]] = None,
                       end_date: Optional[Union[str, date]] = None,
                       limit: Optional[int] = None) -> pd.DataFrame:
        """
        Get OHLCV data for a specific symbol with optional date filtering.

        Args:
            symbol: Stock symbol (str or Symbol)
            start_date: Start date (YYYY-MM-DD format or date object)
            end_date: End date (YYYY-MM-DD format or date object)
            limit: Maximum number of records to return

        Returns:
            DataFrame with OHLCV data sorted by date
            
        Raises:
            SymbolNotFoundError: If symbol doesn't exist
            DataAccessError: If data retrieval fails
        """
        try:
            # Extract symbol string value
            symbol_str = symbol.value if hasattr(symbol, 'value') else symbol

            # Support DateRange passed via start_date for backward compatibility
            if isinstance(start_date, DateRange):
                date_range = start_date
                start_date = date_range.start_date
                end_date = date_range.end_date
            
            # Select only relevant files to avoid scanning the entire dataset
            files = self._find_symbol_files(symbol_str, start_date, end_date)
            if not files:
                return pd.DataFrame(columns=["date", "symbol", "open", "high", "low", "close", "volume"])

            conn = self._get_connection()

            # Apply optional date filters in SQL as well (cheap filter after file pruning)
            where_parts = []
            if start_date:
                start_str = start_date if isinstance(start_date, str) else start_date.strftime('%Y-%m-%d')
                where_parts.append(f"datetime >= '{start_str} 00:00:00'")
            if end_date:
                end_str = end_date if isinstance(end_date, str) else end_date.strftime('%Y-%m-%d')
                where_parts.append(f"datetime <= '{end_str} 23:59:59'")
            where_clause = ("WHERE " + " AND ".join(where_parts)) if where_parts else ""

            limit_clause = f" LIMIT {limit}" if limit else ""

            query = f"""
            SELECT datetime as date, symbol, open, high, low, close, volume
            FROM read_parquet({files})
            {where_clause}
            ORDER BY datetime{limit_clause}
            """

            df = conn.execute(query).fetchdf()
            
            if len(df) > 0:
                df['date'] = pd.to_datetime(df['date'])
                
            logger.debug(f"Retrieved {len(df):,} records for {symbol_str}")
            return df
            
        except Exception as e:
            logger.error(f"Failed to get data for symbol {symbol_str}: {e}")
            raise

    def get_symbols_data(self, 
                        symbols: List[Union[str, Symbol]],
                        start_date: Optional[Union[str, date]] = None,
                        end_date: Optional[Union[str, date]] = None) -> pd.DataFrame:
        """
        Get OHLCV data for multiple symbols.
        
        Args:
            symbols: List of stock symbols
            start_date: Start date (YYYY-MM-DD format or date object)
            end_date: End date (YYYY-MM-DD format or date object)
            
        Returns:
            DataFrame with OHLCV data for all symbols
        """
        symbol_strs = [s.value if hasattr(s, 'value') else s for s in symbols]

        # Gather files for all symbols
        all_files: List[str] = []
        for sym in symbol_strs:
            all_files.extend(self._find_symbol_files(sym, start_date, end_date))

        if not all_files:
            return pd.DataFrame(columns=["date", "symbol", "open", "high", "low", "close", "volume"])

        conn = self._get_connection()

        where_parts = []
        if start_date:
            start_str = start_date if isinstance(start_date, str) else start_date.strftime('%Y-%m-%d')
            where_parts.append(f"datetime >= '{start_str} 00:00:00'")
        if end_date:
            end_str = end_date if isinstance(end_date, str) else end_date.strftime('%Y-%m-%d')
            where_parts.append(f"datetime <= '{end_str} 23:59:59'")
        where_clause = ("WHERE " + " AND ".join(where_parts)) if where_parts else ""

        query = f"""
        SELECT datetime as date, symbol, open, high, low, close, volume
        FROM read_parquet({all_files})
        {where_clause}
        ORDER BY symbol, datetime
        """

        df = conn.execute(query).fetchdf()
        
        if len(df) > 0:
            df['date'] = pd.to_datetime(df['date'])
            
        logger.debug(f"Retrieved {len(df):,} records for {len(symbol_strs)} symbols")
        return df

    def get_date_data(self, 
                     target_date: Union[str, date],
                     symbols: Optional[List[Union[str, Symbol]]] = None) -> pd.DataFrame:
        """
        Get OHLCV data for all symbols on a specific date.
        
        Args:
            target_date: Target date (YYYY-MM-DD format or date object)
            symbols: Optional list of symbols to filter
            
        Returns:
            DataFrame with OHLCV data for the specified date
        """
        date_str = target_date if isinstance(target_date, str) else target_date.strftime('%Y-%m-%d')
        
        files = self._find_date_files(date_str)
        if not files:
            return pd.DataFrame(columns=["date", "symbol", "open", "high", "low", "close", "volume"])

        conn = self._get_connection()

        where_clause = ""
        if symbols:
            symbol_strs = [s.value if hasattr(s, 'value') else s for s in symbols]
            symbol_list = "'" + "', '".join(symbol_strs) + "'"
            where_clause = f"WHERE symbol IN ({symbol_list})"

        query = f"""
        SELECT date, symbol, open, high, low, close, volume
        FROM read_parquet({files})
        {where_clause}
        ORDER BY symbol, date
        """

        df = conn.execute(query).fetchdf()
        
        if len(df) > 0:
            df['date'] = pd.to_datetime(df['date'])
            
        logger.debug(f"Retrieved {len(df):,} records for date {date_str}")
        return df

    def get_latest_data(self, 
                       symbol: Union[str, Symbol],
                       limit: int = 100) -> pd.DataFrame:
        """
        Get the most recent data for a symbol.
        
        Args:
            symbol: Stock symbol
            limit: Number of recent records to return
            
        Returns:
            DataFrame with latest OHLCV data
        """
        if hasattr(symbol, 'value'):
            symbol = symbol.value
            
        files = self._find_symbol_files(symbol)
        if not files:
            return pd.DataFrame(columns=["date", "symbol", "open", "high", "low", "close", "volume"])

        conn = self._get_connection()

        query = f"""
        SELECT datetime as date, symbol, open, high, low, close, volume
        FROM read_parquet({files})
        ORDER BY datetime DESC
        LIMIT {limit}
        """

        df = conn.execute(query).fetchdf()
        
        if len(df) > 0:
            df['date'] = pd.to_datetime(df['date'])
            df = df.sort_values('date').reset_index(drop=True)  # Sort ascending
            
        return df

    def execute_custom_query(self, query: str) -> pd.DataFrame:
        """
        Execute custom SQL query on the market data.
        
        Args:
            query: SQL query string
            
        Returns:
            DataFrame with query results
        """
        conn = self._get_connection()
        return conn.execute(query).fetchdf()

    def get_market_summary(self, 
                          date_filter: Optional[str] = None,
                          year: Optional[int] = None) -> pd.DataFrame:
        """
        Get market summary statistics.
        
        Args:
            date_filter: Optional date filter (e.g., 'date_only >= \'2024-01-01\'')
            year: Optional year to filter the data
            
        Returns:
            DataFrame with summary statistics per symbol
        """
        conn = self._get_connection()
        
        # Determine files based on allowed_years policy and optional explicit year
        wanted_years: List[int] = []
        if year is not None:
            # Explicit request
            if self.allowed_years is None or year in self.allowed_years:
                wanted_years = [year]
            else:
                wanted_years = []
        else:
            # Default: use allowed years policy
            if self.allowed_years is None:
                # All years
                wanted_years = []  # special signal to use wildcard
            else:
                wanted_years = list(self.allowed_years)

        if wanted_years == [] and self.allowed_years is None:
            # wildcard all years
            all_files = glob.glob(str(self.hive_data_dir / "year=*" / "month=*" / "date=*"/ "symbol=*" / "data.parquet"))
        else:
            all_files = []
            for y in wanted_years:
                all_files.extend(glob.glob(str(self.hive_data_dir / f"year={y}" / "month=*" / "date=*"/ "symbol=*" / "data.parquet")))
        
        if not all_files:
            return pd.DataFrame()

        conn.execute(f"CREATE OR REPLACE TEMP VIEW market_data AS SELECT * FROM read_parquet({all_files}, union_by_name=True)")

        where_clause = f"WHERE {date_filter}" if date_filter else ""
        
        query = f"""
        SELECT 
            symbol,
            COUNT(*) as record_count,
            MIN(date) as first_date,
            MAX(date) as last_date,
            AVG(close) as avg_price,
            MIN(low) as min_price,
            MAX(high) as max_price,
            AVG(volume) as avg_volume,
            SUM(volume) as total_volume
        FROM market_data
        {where_clause}
        GROUP BY symbol
        ORDER BY symbol
        """
        
        df = conn.execute(query).fetchdf()
        
        if len(df) > 0:
            df['first_date'] = pd.to_datetime(df['first_date'])
            df['last_date'] = pd.to_datetime(df['last_date'])
            
        return df

    def create_daily_ohlcv(self, 
                          symbols: Optional[List[str]] = None,
                          start_date: Optional[str] = None,
                          end_date: Optional[str] = None) -> pd.DataFrame:
        """
        Aggregate 5-minute data to daily OHLCV bars.
        
        Args:
            symbols: Optional list of symbols to include
            start_date: Start date filter
            end_date: End date filter
            
        Returns:
            DataFrame with daily OHLCV data
        """
        where_clauses = []
        
        if symbols:
            symbol_list = "'" + "', '".join(symbols) + "'"
            where_clauses.append(f"symbol IN ({symbol_list})")
            
        if start_date:
            where_clauses.append(f"date_only >= '{start_date}'")
            
        if end_date:
            where_clauses.append(f"date_only <= '{end_date}'")
        
        where_clause = "WHERE " + " AND ".join(where_clauses) if where_clauses else ""
        
        query = f"""
        SELECT 
            symbol,
            date_only as date,
            FIRST(open ORDER BY date) as open,
            MAX(high) as high,
            MIN(low) as low,
            LAST(close ORDER BY date) as close,
            SUM(volume) as volume
        FROM market_data
        {where_clause}
        GROUP BY symbol, date_only
        ORDER BY symbol, date_only
        """
        
        conn = self._get_connection()
        df = conn.execute(query).fetchdf()
        
        if len(df) > 0:
            df['date'] = pd.to_datetime(df['date'])
            
        return df

    def get_data_quality_report(self) -> Dict[str, Any]:
        """
        Generate data quality report.
        
        Returns:
            Dictionary with data quality metrics
        """
        conn = self._get_connection()
        
        # Basic statistics
        stats_query = """
        SELECT 
            COUNT(*) as total_records,
            COUNT(DISTINCT symbol) as unique_symbols,
            COUNT(DISTINCT date_only) as trading_days,
            MIN(date_only) as first_date,
            MAX(date_only) as last_date
        FROM market_data
        """
        
        stats_df = conn.execute(stats_query).fetchdf()
        
        # Data quality checks
        quality_query = """
        SELECT 
            symbol,
            COUNT(*) as record_count,
            SUM(CASE WHEN open <= 0 OR high <= 0 OR low <= 0 OR close <= 0 THEN 1 ELSE 0 END) as invalid_prices,
            SUM(CASE WHEN volume < 0 THEN 1 ELSE 0 END) as invalid_volumes,
            SUM(CASE WHEN high < GREATEST(open, close) OR low > LEAST(open, close) THEN 1 ELSE 0 END) as invalid_ohlc
        FROM market_data
        GROUP BY symbol
        ORDER BY symbol
        """
        
        quality_df = conn.execute(quality_query).fetchdf()
        
        return {
            'overview': stats_df.iloc[0].to_dict(),
            'symbol_quality': quality_df.to_dict('records')
        }

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        if self._connection:
            self._connection.close()
            self._connection = None
    
    # Implementation of abstract methods from MarketDataPort
    def get_historical_data(self,
                           symbols: List[Symbol],
                           start_date: Union[str, date],
                           end_date: Union[str, date],
                           timeframe: str = "5m") -> Dict[Symbol, List[Dict[str, Any]]]:
        """
        Retrieve historical market data for given symbols.
        
        Args:
            symbols: List of trading symbols
            start_date: Start date for historical data
            end_date: End date for historical data
            timeframe: Data timeframe (5m for 5-minute data)
            
        Returns:
            Dictionary mapping symbols to their historical data
        """
        # Note: Our Hive data is already in 5-minute format
        if timeframe != "5m":
            logger.warning(f"Requested timeframe {timeframe} not available. Using 5m data.")
        
        symbol_strs = [symbol.value for symbol in symbols]
        start_str = start_date.strftime('%Y-%m-%d') if hasattr(start_date, 'strftime') else str(start_date)
        end_str = end_date.strftime('%Y-%m-%d') if hasattr(end_date, 'strftime') else str(end_date)
        
        df = self.get_symbols_data(symbol_strs, start_str, end_str)
        
        # Group by symbol and convert to required format
        result = {}
        for symbol in symbols:
            symbol_data = df[df['symbol'] == symbol.value]
            data_list = []
            
            for _, row in symbol_data.iterrows():
                data_list.append({
                    'timestamp': row['date'],
                    'open': float(row['open']),
                    'high': float(row['high']),
                    'low': float(row['low']),
                    'close': float(row['close']),
                    'volume': int(row['volume'])
                })
            
            result[symbol] = data_list
        
        return result
    
    def get_symbol_info(self, symbol: Symbol) -> Dict[str, Any]:
        """
        Get information about a trading symbol.
        
        Args:
            symbol: Trading symbol
            
        Returns:
            Dictionary with symbol information
        """
        symbol_str = symbol.value
        
        # Check if symbol exists
        available_symbols = self.get_available_symbols()
        if symbol_str not in available_symbols:
            return {'exists': False}
        
        # Get basic statistics for the symbol
        data = self.get_symbol_data(symbol_str, limit=1000)  # Recent data for stats
        
        if len(data) == 0:
            return {'exists': True, 'has_data': False}
        
        return {
            'exists': True,
            'has_data': True,
            'symbol': symbol_str,
            'first_date': data['date'].min().isoformat(),
            'last_date': data['date'].max().isoformat(),
            'record_count': len(data),
            'current_price': float(data['close'].iloc[-1]),
            'price_range': {
                'min': float(data['low'].min()),
                'max': float(data['high'].max())
            },
            'volume_stats': {
                'avg': float(data['volume'].mean()),
                'min': int(data['volume'].min()),
                'max': int(data['volume'].max())
            }
        }
    
    def stream_real_time_data(self, symbols: List[Symbol]) -> Iterator[Dict[str, Any]]:
        """
        Stream real-time market data (not supported with historical Hive data).
        
        Args:
            symbols: List of symbols to stream
            
        Yields:
            Real-time market data
            
        Note:
            This method is not applicable to historical Hive data.
            Returns empty iterator with warning.
        """
        logger.warning("Real-time data streaming not supported with Hive historical data")
        return iter([])  # Empty iterator
    
    def validate_symbol(self, symbol: Symbol) -> bool:
        """
        Validate if a symbol exists in the data.
        
        Args:
            symbol: Symbol to validate
            
        Returns:
            True if symbol exists, False otherwise
        """
        available_symbols = self.get_available_symbols()
        return symbol.value in available_symbols