#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""DuckDB adapter for market data operations."""

import duckdb
import pandas as pd
from typing import List, Dict, Any, Optional, Iterator
from datetime import datetime
from pathlib import Path

# Domain imports
from src.domain.value_objects.market_data.symbol import Symbol
from src.domain.value_objects import Timestamp

# Port imports
from src.application.ports.market_data_port import MarketDataPort


class DuckDBMarketDataAdapter(MarketDataPort):
    """DuckDB implementation of MarketDataPort."""

    def __init__(self, database_path: str = "data/trading.db"):
        """
        Initialize DuckDB adapter.

        Args:
            database_path: Path to DuckDB database file
        """
        self.database_path = database_path
        self._connection = None

    def _get_connection(self) -> duckdb.DuckDBPyConnection:
        """Get or create database connection."""
        if self._connection is None:
            # Ensure data directory exists
            Path(self.database_path).parent.mkdir(parents=True, exist_ok=True)

            self._connection = duckdb.connect(self.database_path)

            # Install and load extensions
            self._connection.execute("INSTALL parquet;")
            self._connection.execute("LOAD parquet;")

            # Create tables if they don't exist
            self._create_tables()

        return self._connection

    def _create_tables(self):
        """Create necessary tables for market data storage."""
        conn = self._get_connection()

        # Create market_data table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS market_data (
                symbol VARCHAR,
                timestamp TIMESTAMP,
                open DOUBLE,
                high DOUBLE,
                low DOUBLE,
                close DOUBLE,
                volume BIGINT,
                PRIMARY KEY (symbol, timestamp)
            )
        """)

        # Create symbol_info table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS symbol_info (
                symbol VARCHAR PRIMARY KEY,
                name VARCHAR,
                sector VARCHAR,
                industry VARCHAR,
                exchange VARCHAR,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

    def get_historical_data(
        self,
        symbols: List[Symbol],
        start_date: Timestamp,
        end_date: Timestamp,
        timeframe: str = "1m"
    ) -> Dict[Symbol, List[Dict[str, Any]]]:
        """
        Retrieve historical market data from DuckDB.

        Args:
            symbols: List of trading symbols
            start_date: Start date for data retrieval
            end_date: End date for data retrieval
            timeframe: Data timeframe (ignored for now, uses stored data)

        Returns:
            Dictionary mapping symbols to their historical data
        """
        conn = self._get_connection()

        result = {}

        for symbol in symbols:
            try:
                query = """
                    SELECT symbol, timestamp, open, high, low, close, volume
                    FROM market_data
                    WHERE symbol = ?
                    AND timestamp >= ?
                    AND timestamp <= ?
                    ORDER BY timestamp
                """

                df = conn.execute(query, (str(symbol), start_date.to_datetime(), end_date.to_datetime())).fetchdf()

                result[symbol] = df.to_dict('records')

            except Exception as e:
                print(f"Error fetching data for {symbol}: {e}")
                result[symbol] = []

        return result

    def get_latest_data(
        self,
        symbols: List[Symbol],
        limit: int = 100
    ) -> Dict[Symbol, List[Dict[str, Any]]]:
        """
        Get the most recent market data for symbols.

        Args:
            symbols: List of trading symbols
            limit: Number of recent data points to retrieve

        Returns:
            Dictionary mapping symbols to their latest data
        """
        conn = self._get_connection()

        result = {}

        for symbol in symbols:
            try:
                query = """
                    SELECT symbol, timestamp, open, high, low, close, volume
                    FROM market_data
                    WHERE symbol = ?
                    ORDER BY timestamp DESC
                    LIMIT ?
                """

                df = conn.execute(query, (str(symbol), limit)).fetchdf()

                # Reverse to get chronological order
                result[symbol] = df.iloc[::-1].to_dict('records')

            except Exception as e:
                print(f"Error fetching latest data for {symbol}: {e}")
                result[symbol] = []

        return result

    def stream_real_time_data(
        self,
        symbols: List[Symbol]
    ) -> Iterator[Dict[Symbol, Dict[str, Any]]]:
        """
        Stream real-time market data for symbols.
        Note: DuckDB is not designed for real-time streaming.
        This is a placeholder implementation.

        Args:
            symbols: List of trading symbols

        Yields:
            Real-time market data updates
        """
        # This is a placeholder - real-time streaming would require
        # a different adapter (e.g., WebSocket, Kafka, etc.)
        raise NotImplementedError("Real-time streaming not supported by DuckDB adapter")

    def get_symbol_info(self, symbol: Symbol) -> Dict[str, Any]:
        """
        Get metadata information about a symbol.

        Args:
            symbol: Trading symbol

        Returns:
            Symbol metadata including name, sector, etc.
        """
        conn = self._get_connection()

        try:
            query = """
                SELECT symbol, name, sector, industry, exchange, created_at
                FROM symbol_info
                WHERE symbol = ?
            """

            df = conn.execute(query, (str(symbol),)).fetchdf()

            if df.empty:
                return {
                    "symbol": str(symbol),
                    "name": "Unknown",
                    "sector": "Unknown",
                    "industry": "Unknown",
                    "exchange": "Unknown"
                }

            row = df.iloc[0]
            return {
                "symbol": row["symbol"],
                "name": row["name"] or "Unknown",
                "sector": row["sector"] or "Unknown",
                "industry": row["industry"] or "Unknown",
                "exchange": row["exchange"] or "Unknown",
                "created_at": row["created_at"]
            }

        except Exception as e:
            print(f"Error fetching symbol info for {symbol}: {e}")
            return {
                "symbol": str(symbol),
                "name": "Unknown",
                "sector": "Unknown",
                "industry": "Unknown",
                "exchange": "Unknown"
            }

    def validate_symbol(self, symbol: Symbol) -> bool:
        """
        Validate if a symbol is available and tradable.

        Args:
            symbol: Trading symbol to validate

        Returns:
            True if symbol is valid and available
        """
        conn = self._get_connection()

        try:
            query = """
                SELECT COUNT(*) as count
                FROM market_data
                WHERE symbol = ?
                AND timestamp >= date('now', '-30 days')
            """

            df = conn.execute(query, (str(symbol),)).fetchdf()

            return df.iloc[0]["count"] > 0

        except Exception as e:
            print(f"Error validating symbol {symbol}: {e}")
            return False

    def load_from_parquet_files(self, data_directory: str = "data") -> bool:
        """
        Load market data from Parquet files into DuckDB.

        Args:
            data_directory: Directory containing Parquet files

        Returns:
            True if data was loaded successfully
        """
        conn = self._get_connection()

        try:
            # Load all Parquet files matching *_minute.parquet pattern
            data_path = Path(data_directory)

            # Create a view for all market data
            conn.execute(f"""
                CREATE OR REPLACE VIEW market_data_view AS
                SELECT * FROM read_parquet('{data_path}/*_minute.parquet')
            """)

            # Insert data into the table (if not already present)
            conn.execute("""
                INSERT OR IGNORE INTO market_data
                SELECT * FROM market_data_view
            """)

            # Update symbol information
            conn.execute("""
                INSERT OR IGNORE INTO symbol_info (symbol, name)
                SELECT DISTINCT
                    symbol,
                    symbol as name
                FROM market_data_view
            """)

            print(f"Successfully loaded market data from {data_directory}")
            return True

        except Exception as e:
            print(f"Error loading Parquet data: {e}")
            return False

    def close(self):
        """Close the database connection."""
        if self._connection:
            self._connection.close()
            self._connection = None
