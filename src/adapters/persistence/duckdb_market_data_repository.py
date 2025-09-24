#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DuckDB Market Data Repository Adapter

This module implements market data access using DuckDB.
Contains ALL database-specific logic and SQL queries.

SEPARATION OF CONCERNS:
- This adapter handles ALL database concerns (connections, SQL, transactions)
- Business logic in domain layer has NO knowledge of database implementation
- Application layer depends only on the abstract repository interface
"""

import logging
from typing import List, Optional, Dict
from datetime import datetime
from decimal import Decimal
import duckdb

from src.application.ports.market_data_repository import MarketDataRepository
from src.domain.value_objects.market_data.symbol import Symbol
from src.domain.value_objects.portfolio.price import Price
from src.domain.value_objects.market_data.market_data_point import MarketDataPoint

logger = logging.getLogger(__name__)


class DuckDBMarketDataRepository(MarketDataRepository):
    """
    DuckDB implementation of market data repository.
    
    Contains ALL database-specific logic:
    - SQL queries
    - Connection management
    - Data type conversions
    - Error handling for database operations
    """
    
    def __init__(self, database_path: str = "data/trading.db"):
        """
        Initialize DuckDB market data repository.
        
        Args:
            database_path: Path to DuckDB database file
        """
        self.database_path = database_path
        self._connection: Optional[duckdb.DuckDBPyConnection] = None
        self._ensure_connection()
        self._create_tables_if_needed()
        
        logger.info(f"DuckDB market data repository initialized: {database_path}")
    
    def _ensure_connection(self) -> None:
        """Ensure database connection is active."""
        if self._connection is None:
            try:
                self._connection = duckdb.connect(self.database_path)
                logger.debug("DuckDB connection established")
            except Exception as e:
                logger.error(f"Failed to connect to DuckDB: {e}")
                raise
    
    def _create_tables_if_needed(self) -> None:
        """Create required tables if they don't exist."""
        try:
            # Create market data table
            self._connection.execute("""
                CREATE TABLE IF NOT EXISTS market_data (
                    symbol VARCHAR NOT NULL,
                    timestamp TIMESTAMP NOT NULL,
                    open DECIMAL(10,4) NOT NULL,
                    high DECIMAL(10,4) NOT NULL,
                    low DECIMAL(10,4) NOT NULL,
                    close DECIMAL(10,4) NOT NULL,
                    volume BIGINT NOT NULL,
                    PRIMARY KEY (symbol, timestamp)
                )
            """)
            
            # Create index for performance
            self._connection.execute("""
                CREATE INDEX IF NOT EXISTS idx_market_data_symbol_timestamp 
                ON market_data (symbol, timestamp DESC)
            """)
            
            logger.debug("Market data tables created/verified")
            
        except Exception as e:
            logger.error(f"Failed to create tables: {e}")
            raise
    
    def get_latest_price(self, symbol: Symbol) -> Optional[Price]:
        """Get latest price for symbol - pure data access."""
        try:
            self._ensure_connection()
            
            # SQL query - database concern only
            query = """
                SELECT close 
                FROM market_data 
                WHERE symbol = ? 
                ORDER BY timestamp DESC 
                LIMIT 1
            """
            
            result = self._connection.execute(query, [symbol.value]).fetchone()
            
            if result:
                return Price(value=Decimal(str(result[0])))
            
            return None
            
        except Exception as e:
            logger.error(f"Failed to get latest price for {symbol.value}: {e}")
            return None
    
    def get_historical_data(self, symbol: Symbol, 
                          start_date: datetime, 
                          end_date: datetime) -> List[MarketDataPoint]:
        """Get historical data - pure data access with SQL queries."""
        try:
            self._ensure_connection()
            
            # SQL query - database concern only
            query = """
                SELECT symbol, timestamp, open, high, low, close, volume
                FROM market_data 
                WHERE symbol = ? 
                  AND timestamp >= ? 
                  AND timestamp <= ?
                ORDER BY timestamp ASC
            """
            
            results = self._connection.execute(
                query, 
                [symbol.value, start_date, end_date]
            ).fetchall()
            
            # Convert database rows to domain objects
            market_data_points = []
            for row in results:
                point = MarketDataPoint(
                    symbol=Symbol(value=row[0]),
                    timestamp=row[1],
                    open=Price(value=Decimal(str(row[2]))),
                    high=Price(value=Decimal(str(row[3]))),
                    low=Price(value=Decimal(str(row[4]))),
                    close=Price(value=Decimal(str(row[5]))),
                    volume=int(row[6])
                )
                market_data_points.append(point)
            
            return market_data_points
            
        except Exception as e:
            logger.error(f"Failed to get historical data for {symbol.value}: {e}")
            return []
    
    def get_latest_bars(self, symbol: Symbol, count: int = 1) -> List[MarketDataPoint]:
        """Get latest N bars - pure data access."""
        try:
            self._ensure_connection()
            
            # SQL query - database concern only
            query = """
                SELECT symbol, timestamp, open, high, low, close, volume
                FROM market_data 
                WHERE symbol = ? 
                ORDER BY timestamp DESC 
                LIMIT ?
            """
            
            results = self._connection.execute(query, [symbol.value, count]).fetchall()
            
            # Convert to domain objects and reverse to chronological order
            market_data_points = []
            for row in reversed(results):  # Reverse for chronological order
                point = MarketDataPoint(
                    symbol=Symbol(value=row[0]),
                    timestamp=row[1],
                    open=Price(value=Decimal(str(row[2]))),
                    high=Price(value=Decimal(str(row[3]))),
                    low=Price(value=Decimal(str(row[4]))),
                    close=Price(value=Decimal(str(row[5]))),
                    volume=int(row[6])
                )
                market_data_points.append(point)
            
            return market_data_points
            
        except Exception as e:
            logger.error(f"Failed to get latest bars for {symbol.value}: {e}")
            return []
    
    def get_latest_bar_values(self, symbol: Symbol, field: str, count: int = 1) -> List[float]:
        """Get latest N values for specific field - pure data access."""
        try:
            self._ensure_connection()
            
            # Validate field name to prevent SQL injection
            valid_fields = ['open', 'high', 'low', 'close', 'volume']
            if field.lower() not in valid_fields:
                raise ValueError(f"Invalid field: {field}. Must be one of {valid_fields}")
            
            # SQL query - database concern only
            query = f"""
                SELECT {field.lower()}
                FROM market_data 
                WHERE symbol = ? 
                ORDER BY timestamp DESC 
                LIMIT ?
            """
            
            results = self._connection.execute(query, [symbol.value, count]).fetchall()
            
            # Convert to list and reverse for chronological order
            values = [float(row[0]) for row in reversed(results)]
            return values
            
        except Exception as e:
            logger.error(f"Failed to get latest {field} values for {symbol.value}: {e}")
            return []
    
    def get_available_symbols(self) -> List[Symbol]:
        """Get all available symbols - pure data access."""
        try:
            self._ensure_connection()
            
            # SQL query - database concern only
            query = "SELECT DISTINCT symbol FROM market_data ORDER BY symbol"
            results = self._connection.execute(query).fetchall()
            
            return [Symbol(value=row[0]) for row in results]
            
        except Exception as e:
            logger.error(f"Failed to get available symbols: {e}")
            return []
    
    def get_date_range(self, symbol: Symbol) -> Optional[tuple[datetime, datetime]]:
        """Get available date range for symbol - pure data access."""
        try:
            self._ensure_connection()
            
            # SQL query - database concern only
            query = """
                SELECT MIN(timestamp) as start_date, MAX(timestamp) as end_date
                FROM market_data 
                WHERE symbol = ?
            """
            
            result = self._connection.execute(query, [symbol.value]).fetchone()
            
            if result and result[0] and result[1]:
                return (result[0], result[1])
            
            return None
            
        except Exception as e:
            logger.error(f"Failed to get date range for {symbol.value}: {e}")
            return None
    
    def symbol_exists(self, symbol: Symbol) -> bool:
        """Check if symbol exists - pure data access."""
        try:
            self._ensure_connection()
            
            # SQL query - database concern only
            query = "SELECT 1 FROM market_data WHERE symbol = ? LIMIT 1"
            result = self._connection.execute(query, [symbol.value]).fetchone()
            
            return result is not None
            
        except Exception as e:
            logger.error(f"Failed to check if symbol exists {symbol.value}: {e}")
            return False
    
    def get_market_data_for_symbols(self, symbols: List[Symbol],
                                  start_date: datetime,
                                  end_date: datetime) -> Dict[str, List[MarketDataPoint]]:
        """Get historical data for multiple symbols - pure data access."""
        try:
            self._ensure_connection()
            
            # Create parameter placeholders for SQL IN clause
            symbol_values = [s.value for s in symbols]
            placeholders = ','.join(['?' for _ in symbol_values])
            
            # SQL query - database concern only
            query = f"""
                SELECT symbol, timestamp, open, high, low, close, volume
                FROM market_data 
                WHERE symbol IN ({placeholders})
                  AND timestamp >= ? 
                  AND timestamp <= ?
                ORDER BY symbol, timestamp ASC
            """
            
            params = symbol_values + [start_date, end_date]
            results = self._connection.execute(query, params).fetchall()
            
            # Group results by symbol
            data_by_symbol = {}
            for row in results:
                symbol_str = row[0]
                if symbol_str not in data_by_symbol:
                    data_by_symbol[symbol_str] = []
                
                point = MarketDataPoint(
                    symbol=Symbol(value=row[0]),
                    timestamp=row[1],
                    open=Price(value=Decimal(str(row[2]))),
                    high=Price(value=Decimal(str(row[3]))),
                    low=Price(value=Decimal(str(row[4]))),
                    close=Price(value=Decimal(str(row[5]))),
                    volume=int(row[6])
                )
                data_by_symbol[symbol_str].append(point)
            
            return data_by_symbol
            
        except Exception as e:
            logger.error(f"Failed to get market data for multiple symbols: {e}")
            return {}
    
    def get_latest_prices_for_symbols(self, symbols: List[Symbol]) -> Dict[str, Price]:
        """Get latest prices for multiple symbols - pure data access."""
        try:
            self._ensure_connection()
            
            # Create parameter placeholders for SQL IN clause
            symbol_values = [s.value for s in symbols]
            placeholders = ','.join(['?' for _ in symbol_values])
            
            # SQL query with window function to get latest price per symbol
            query = f"""
                SELECT symbol, close
                FROM (
                    SELECT symbol, close, 
                           ROW_NUMBER() OVER (PARTITION BY symbol ORDER BY timestamp DESC) as rn
                    FROM market_data 
                    WHERE symbol IN ({placeholders})
                ) ranked
                WHERE rn = 1
            """
            
            results = self._connection.execute(query, symbol_values).fetchall()
            
            # Convert to dictionary
            prices = {}
            for row in results:
                prices[row[0]] = Price(value=Decimal(str(row[1])))
            
            return prices
            
        except Exception as e:
            logger.error(f"Failed to get latest prices for multiple symbols: {e}")
            return {}
    
    def close(self) -> None:
        """Close database connection - infrastructure concern."""
        if self._connection:
            try:
                self._connection.close()
                self._connection = None
                logger.debug("DuckDB connection closed")
            except Exception as e:
                logger.error(f"Error closing DuckDB connection: {e}")
    
    def __del__(self):
        """Cleanup on destruction."""
        self.close()