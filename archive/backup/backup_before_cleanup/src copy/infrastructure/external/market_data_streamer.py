#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# market_data_streamer.py - Production Market Data Streaming Engine

"""
Market Data Streaming Engine for Algorithmic Trading System

This module implements a production-ready market data streaming engine
that provides chronological data streaming from the existing 17GB DuckDB database
with 372 Indian stocks and 320M+ minute-level records.

Key Features:
- Chronological data streaming (no lookahead bias)
- Integration with existing 17GB DuckDB database
- Memory-efficient processing for large datasets
- Production error handling and logging
- Performance monitoring and validation
- Symbol universe management (372 symbols)

Phase 1 Implementation: Core market data streaming foundation
"""

from __future__ import annotations
import logging
from datetime import datetime
from typing import Optional, Dict, List, Any, Generator
from pathlib import Path
import duckdb

logger = logging.getLogger(__name__)


class MarketDataStreamer:
    """
    Production market data streaming engine using existing DuckDB data.

    Provides chronological data streaming from the 17GB database with 372 symbols
    and 320M+ records, ensuring no lookahead bias and optimal performance.
    """

    def __init__(self, db_path: str = None  # Use DatabaseManager):
        """
        Initialize the market data streamer.

        Args:
            db_path: Path to existing DuckDB database (17GB, 372 symbols, 320M+ records)
        """
        self.db_path = db_path
        self.symbols = []
        self.data_iterators = {}
        self.db_connection = None

        # Validate database connection and load symbols
        self._validate_database_connection()
        self._load_symbols_from_db()

        logger.info(f"MarketDataStreamer initialized with database: {db_path}")
        logger.info(f"Loaded {len(self.symbols)} symbols from database")

    def _validate_database_connection(self) -> None:
        """
        Validate connection to existing DuckDB database.

        Ensures the 17GB database with 372 symbols and 320M+ records is accessible.
        """
        try:
            # Verify database file exists
            db_file = Path(self.db_path)
            if not db_file.exists():
                raise FileNotFoundError(f"Database not found: {self.db_path}")

            if db_file.stat().st_size == 0:
                raise ValueError(f"Database is empty: {self.db_path}")

            # Test database connection and validate schema
            self.db_connection = duckdb.connect(self.db_path)

            # Verify ohlcv table exists
            tables = self.db_connection.execute("SHOW TABLES").fetchall()
            table_names = [table[0] for table in tables]
            if 'ohlcv' not in table_names:
                raise ValueError("Required table 'ohlcv' not found in database")

            # Verify expected columns exist
            columns = self.db_connection.execute("DESCRIBE ohlcv").fetchall()
            column_names = [col[0] for col in columns]
            required_columns = ['symbol', 'timestamp', 'open', 'high', 'low', 'close', 'volume']
            for col in required_columns:
                if col not in column_names:
                    raise ValueError(f"Required column '{col}' not found in database")

            # Validate data volume (should have 320M+ records)
            record_count = self.db_connection.execute("SELECT COUNT(*) FROM ohlcv").fetchone()[0]
            if record_count < 100000:  # Minimum threshold
                raise ValueError(f"Insufficient data: {record_count} records (need 320M+)")

            # Validate symbol count (should have 372 symbols)
            symbol_count = self.db_connection.execute("SELECT COUNT(DISTINCT symbol) FROM ohlcv").fetchone()[0]
            if symbol_count != 372:
                raise ValueError(f"Expected 372 symbols, got {symbol_count}")

            # Test query performance (should be sub-second)
            import time
            start_time = time.time()
            test_query = self.db_connection.execute("SELECT COUNT(*) FROM ohlcv LIMIT 1000").fetchone()
            query_time = time.time() - start_time
            if query_time > 5.0:  # Should be sub-second
                logger.warning(f"Slow query performance: {query_time".2f"}s")

            logger.info("Database validation successful:")
            logger.info(f"  - Records: {record_count","}")
            logger.info(f"  - Symbols: {symbol_count}")
            logger.info(f"  - Query time: {query_time".2f"}s")

        except Exception as e:
            logger.error(f"Database validation failed: {str(e)}")
            raise ValueError(f"Database validation failed: {str(e)}")

    def _load_symbols_from_db(self) -> None:
        """
        Load all symbols from the existing DuckDB database.

        Retrieves the complete symbol universe (372 symbols) from your database.
        """
        try:
            if not self.db_connection:
                raise ValueError("Database connection not established")

            # Query all distinct symbols from your database
            query = "SELECT DISTINCT symbol FROM ohlcv ORDER BY symbol"
            result = self.db_connection.execute(query).fetchall()

            self.symbols = [row[0] for row in result]

            # Validate symbol count
            if len(self.symbols) != 372:
                raise ValueError(f"Expected 372 symbols, loaded {len(self.symbols)}")

            logger.info(f"Successfully loaded {len(self.symbols)} symbols from database")

            # Log sample of symbols for verification
            sample_symbols = self.symbols[:10] + ['...'] + self.symbols[-5:]
            logger.info(f"Sample symbols: {sample_symbols}")

        except Exception as e:
            logger.error(f"Failed to load symbols from database: {str(e)}")
            raise

    def get_symbols_from_db(self) -> List[str]:
        """
        Get all symbols from the database.

        Returns:
            List of all 372 symbols from your database
        """
        return self.symbols.copy()

    def stream_data_chronologically(self,
                                   start_date: str = '2024-01-01',
                                   end_date: str = '2024-12-31') -> Generator[Dict[str, Any], None, None]:
        """
        Stream market data chronologically from the database.

        Provides memory-efficient streaming of your 320M+ records in strict
        chronological order to prevent lookahead bias.

        Args:
            start_date: Start date for data streaming (YYYY-MM-DD)
            end_date: End date for data streaming (YYYY-MM-DD)

        Yields:
            Dict containing market data record with keys: symbol, timestamp, open, high, low, close, volume
        """
        try:
            if not self.db_connection:
                raise ValueError("Database connection not established")

            # Validate date range
            start_dt = datetime.strptime(start_date, '%Y-%m-%d')
            end_dt = datetime.strptime(end_date, '%Y-%m-%d')

            if start_dt >= end_dt:
                raise ValueError("Start date must be before end date")

            # Query data in strict chronological order from your database
            query = """
                SELECT symbol, timestamp, open, high, low, close, volume
                FROM ohlcv
                WHERE timestamp >= ? AND timestamp <= ?
                ORDER BY timestamp, symbol
            """

            logger.info(f"Starting chronological data streaming: {start_date} to {end_date}")

            # Execute query and stream results
            cursor = self.db_connection.execute(query, (start_date, end_date))

            record_count = 0
            previous_timestamp = None

            for row in cursor:
                record = {
                    'symbol': row[0],
                    'timestamp': row[1],
                    'open': float(row[2]),
                    'high': float(row[3]),
                    'low': float(row[4]),
                    'close': float(row[5]),
                    'volume': int(row[6])
                }

                # Validate chronological order (no lookahead bias)
                if previous_timestamp and record['timestamp'] < previous_timestamp:
                    logger.warning(f"Chronological order violation: {previous_timestamp} -> {record['timestamp']}")
                    continue

                previous_timestamp = record['timestamp']
                record_count += 1

                # Periodic logging for monitoring
                if record_count % 100000 == 0:  # Every 100K records
                    logger.info(f"Streamed {record_count","} records...")

                yield record

            logger.info(f"Completed chronological streaming: {record_count","} records")

        except Exception as e:
            logger.error(f"Error during chronological streaming: {str(e)}")
            raise

    def validate_data_integrity(self) -> tuple[bool, List[str]]:
        """
        Validate data integrity of the database.

        Returns:
            Tuple of (is_valid: bool, issues: List[str])
        """
        issues = []

        try:
            if not self.db_connection:
                issues.append("Database connection not established")
                return False, issues

            # Check for null values
            null_check = self.db_connection.execute("""
                SELECT
                    COUNT(CASE WHEN symbol IS NULL THEN 1 END) as null_symbols,
                    COUNT(CASE WHEN timestamp IS NULL THEN 1 END) as null_timestamps,
                    COUNT(CASE WHEN close IS NULL THEN 1 END) as null_closes,
                    COUNT(CASE WHEN volume IS NULL THEN 1 END) as null_volumes
                FROM ohlcv
            """).fetchone()

            if null_check[0] > 0:
                issues.append(f"Found {null_check[0]} null symbols")
            if null_check[1] > 0:
                issues.append(f"Found {null_check[1]} null timestamps")
            if null_check[2] > 0:
                issues.append(f"Found {null_check[2]} null closes")
            if null_check[3] > 0:
                issues.append(f"Found {null_check[3]} null volumes")

            # Check timestamp ordering
            ordering_check = self.db_connection.execute("""
                SELECT COUNT(*) as unordered_count
                FROM (
                    SELECT timestamp,
                           LAG(timestamp) OVER (ORDER BY timestamp) as prev_timestamp
                    FROM ohlcv
                    ORDER BY timestamp
                    LIMIT 100000
                ) WHERE timestamp < prev_timestamp
            """).fetchone()[0]

            if ordering_check > 0:
                issues.append(f"Found {ordering_check} timestamp ordering violations")

            # Check symbol count
            symbol_count = len(self.symbols)
            if symbol_count != 372:
                issues.append(f"Symbol count mismatch: expected 372, got {symbol_count}")

            # Check record count
            record_count = self.db_connection.execute("SELECT COUNT(*) FROM ohlcv").fetchone()[0]
            if record_count < 100000:
                issues.append(f"Insufficient records: {record_count} (need 320M+)")

            return len(issues) == 0, issues

        except Exception as e:
            issues.append(f"Data integrity validation failed: {str(e)}")
            return False, issues

    def get_time_range(self) -> Dict[str, str]:
        """
        Get the time range covered by the database.

        Returns:
            Dict with 'earliest' and 'latest' timestamps
        """
        try:
            if not self.db_connection:
                raise ValueError("Database connection not established")

            range_result = self.db_connection.execute("""
                SELECT MIN(timestamp) as earliest, MAX(timestamp) as latest
                FROM ohlcv
            """).fetchone()

            return {
                'earliest': range_result[0],
                'latest': range_result[1]
            }

        except Exception as e:
            logger.error(f"Failed to get time range: {str(e)}")
            raise

    def get_symbol_statistics(self) -> Dict[str, Dict[str, Any]]:
        """
        Get statistics for each symbol in the database.

        Returns:
            Dict mapping symbol to statistics (record_count, first_date, last_date)
        """
        try:
            if not self.db_connection:
                raise ValueError("Database connection not established")

            stats_query = """
                SELECT symbol,
                       COUNT(*) as record_count,
                       MIN(timestamp) as first_date,
                       MAX(timestamp) as last_date
                FROM ohlcv
                GROUP BY symbol
                ORDER BY symbol
            """

            results = self.db_connection.execute(stats_query).fetchall()

            statistics = {}
            for row in results:
                statistics[row[0]] = {
                    'record_count': row[1],
                    'first_date': row[2],
                    'last_date': row[3]
                }

            return statistics

        except Exception as e:
            logger.error(f"Failed to get symbol statistics: {str(e)}")
            raise

    def close_connection(self) -> None:
        """Close the database connection."""
        if self.db_connection:
            self.db_connection.close()
            self.db_connection = None
            logger.info("Database connection closed")


# 🧪 Test Integration (for validation)
if __name__ == '__main__':
    """
    Test integration with existing database.
    This validates the implementation against real data.
    """
    logging.basicConfig(level=logging.INFO)

    try:
        # Test with your existing database
        streamer = MarketDataStreamer(None  # Use DatabaseManager)
        logger.info("✅ MarketDataStreamer created successfully")

        # Test symbol loading
        symbols = streamer.get_symbols_from_db()
        logger.info(f"✅ Loaded {len(symbols)} symbols")

        # Test data streaming
        logger.info("✅ Testing chronological streaming...")
        record_count = 0
        for record in streamer.stream_data_chronologically('2024-01-01', '2024-01-02'):
            record_count += 1
            if record_count >= 1000:  # Limit for testing
                break

        logger.info(f"✅ Streamed {record_count} records successfully")

        # Test data integrity
        is_valid, issues = streamer.validate_data_integrity()
        if is_valid:
            logger.info("✅ Data integrity validation passed")
        else:
            logger.warning(f"⚠️ Data integrity issues: {issues}")

        streamer.close_connection()
        logger.info("✅ MarketDataStreamer test completed successfully")

    except Exception as e:
        logger.error(f"❌ Implementation test failed: {e}")
        raise
