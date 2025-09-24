#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DuckDB Portfolio Repository Adapter

This module implements portfolio data access using DuckDB.
Contains ALL database-specific logic and SQL queries.

SEPARATION OF CONCERNS:
- This adapter handles ALL database concerns (connections, SQL, transactions)
- Business logic in domain layer has NO knowledge of database implementation
- Application layer depends only on the abstract repository interface
"""

import logging
import json
from typing import List, Optional, Dict
from datetime import datetime
from decimal import Decimal
import duckdb

from src.application.ports.portfolio_repository import PortfolioRepository
from src.domain.entities.portfolio.portfolio import Portfolio, Position, Trade, PositionSide
from src.domain.value_objects.market_data.symbol import Symbol
from src.domain.value_objects.portfolio.money import Money
from src.domain.value_objects.portfolio.price import Price
from src.domain.value_objects.portfolio.quantity import Quantity

logger = logging.getLogger(__name__)


class DuckDBPortfolioRepository(PortfolioRepository):
    """
    DuckDB implementation of portfolio repository.
    
    Contains ALL database-specific logic:
    - SQL queries for portfolio data
    - Connection management
    - Data serialization/deserialization
    - Transaction handling
    """
    
    def __init__(self, database_path: str = "data/trading.db"):
        """
        Initialize DuckDB portfolio repository.
        
        Args:
            database_path: Path to DuckDB database file
        """
        self.database_path = database_path
        self._connection: Optional[duckdb.DuckDBPyConnection] = None
        self._ensure_connection()
        self._create_tables_if_needed()
        
        logger.info(f"DuckDB portfolio repository initialized: {database_path}")
    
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
            # Create portfolios table
            self._connection.execute("""
                CREATE TABLE IF NOT EXISTS portfolios (
                    portfolio_id VARCHAR PRIMARY KEY,
                    cash_balance DECIMAL(15,4) NOT NULL,
                    positions_json TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Create trades table
            self._connection.execute("""
                CREATE TABLE IF NOT EXISTS trades (
                    trade_id VARCHAR PRIMARY KEY,
                    portfolio_id VARCHAR NOT NULL,
                    symbol VARCHAR NOT NULL,
                    quantity DECIMAL(15,4) NOT NULL,
                    price DECIMAL(10,4) NOT NULL,
                    side VARCHAR NOT NULL,
                    timestamp TIMESTAMP NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (portfolio_id) REFERENCES portfolios(portfolio_id)
                )
            """)
            
            # Create portfolio value history table
            self._connection.execute("""
                CREATE TABLE IF NOT EXISTS portfolio_value_history (
                    portfolio_id VARCHAR NOT NULL,
                    timestamp TIMESTAMP NOT NULL,
                    portfolio_value DECIMAL(15,4) NOT NULL,
                    PRIMARY KEY (portfolio_id, timestamp),
                    FOREIGN KEY (portfolio_id) REFERENCES portfolios(portfolio_id)
                )
            """)
            
            # Create indexes for performance
            self._connection.execute("""
                CREATE INDEX IF NOT EXISTS idx_trades_portfolio_timestamp 
                ON trades (portfolio_id, timestamp DESC)
            """)
            
            self._connection.execute("""
                CREATE INDEX IF NOT EXISTS idx_portfolio_value_history_portfolio_timestamp 
                ON portfolio_value_history (portfolio_id, timestamp DESC)
            """)
            
            logger.debug("Portfolio tables created/verified")
            
        except Exception as e:
            logger.error(f"Failed to create portfolio tables: {e}")
            raise
    
    def get_by_id(self, portfolio_id: str) -> Optional[Portfolio]:
        """Get portfolio by ID - pure data access."""
        try:
            self._ensure_connection()
            
            # SQL query - database concern only
            query = """
                SELECT cash_balance, positions_json
                FROM portfolios 
                WHERE portfolio_id = ?
            """
            
            result = self._connection.execute(query, [portfolio_id]).fetchone()
            
            if not result:
                return None
            
            # Convert database row to domain object
            cash_balance = Money(value=Decimal(str(result[0])))
            positions_data = json.loads(result[1])
            
            # Deserialize positions
            positions = {}
            for symbol_str, pos_data in positions_data.items():
                position = Position(
                    symbol=Symbol(value=pos_data['symbol']),
                    quantity=Quantity(value=pos_data['quantity']),
                    side=PositionSide(pos_data['side']),
                    average_cost=Price(value=Decimal(str(pos_data['average_cost']))),
                    market_price=Price(value=Decimal(str(pos_data['market_price'])))
                )
                positions[symbol_str] = position
            
            return Portfolio(cash_balance=cash_balance, positions=positions)
            
        except Exception as e:
            logger.error(f"Failed to get portfolio {portfolio_id}: {e}")
            return None
    
    def save(self, portfolio: Portfolio, portfolio_id: str) -> None:
        """Save portfolio state - pure data access."""
        try:
            self._ensure_connection()
            
            # Serialize positions to JSON - database concern
            positions_data = {}
            for symbol_str, position in portfolio.positions.items():
                positions_data[symbol_str] = {
                    'symbol': position.symbol.value,
                    'quantity': float(position.quantity.value),
                    'side': position.side.value,
                    'average_cost': float(position.average_cost.value),
                    'market_price': float(position.market_price.value)
                }
            
            positions_json = json.dumps(positions_data)
            
            # SQL upsert - database concern only
            query = """
                INSERT OR REPLACE INTO portfolios 
                (portfolio_id, cash_balance, positions_json, updated_at)
                VALUES (?, ?, ?, CURRENT_TIMESTAMP)
            """
            
            self._connection.execute(query, [
                portfolio_id,
                float(portfolio.cash_balance.value),
                positions_json
            ])
            
            logger.debug(f"Portfolio {portfolio_id} saved successfully")
            
        except Exception as e:
            logger.error(f"Failed to save portfolio {portfolio_id}: {e}")
            raise
    
    def get_all_portfolios(self) -> List[tuple[str, Portfolio]]:
        """Get all portfolios - pure data access."""
        try:
            self._ensure_connection()
            
            # SQL query - database concern only
            query = """
                SELECT portfolio_id, cash_balance, positions_json
                FROM portfolios 
                ORDER BY portfolio_id
            """
            
            results = self._connection.execute(query).fetchall()
            
            portfolios = []
            for row in results:
                portfolio_id = row[0]
                cash_balance = Money(value=Decimal(str(row[1])))
                positions_data = json.loads(row[2])
                
                # Deserialize positions
                positions = {}
                for symbol_str, pos_data in positions_data.items():
                    position = Position(
                        symbol=Symbol(value=pos_data['symbol']),
                        quantity=Quantity(value=pos_data['quantity']),
                        side=PositionSide(pos_data['side']),
                        average_cost=Price(value=Decimal(str(pos_data['average_cost']))),
                        market_price=Price(value=Decimal(str(pos_data['market_price'])))
                    )
                    positions[symbol_str] = position
                
                portfolio = Portfolio(cash_balance=cash_balance, positions=positions)
                portfolios.append((portfolio_id, portfolio))
            
            return portfolios
            
        except Exception as e:
            logger.error(f"Failed to get all portfolios: {e}")
            return []
    
    def delete(self, portfolio_id: str) -> None:
        """Delete portfolio by ID - pure data access."""
        try:
            self._ensure_connection()
            
            # Delete related data first (foreign key constraints)
            self._connection.execute("DELETE FROM portfolio_value_history WHERE portfolio_id = ?", [portfolio_id])
            self._connection.execute("DELETE FROM trades WHERE portfolio_id = ?", [portfolio_id])
            self._connection.execute("DELETE FROM portfolios WHERE portfolio_id = ?", [portfolio_id])
            
            logger.debug(f"Portfolio {portfolio_id} deleted successfully")
            
        except Exception as e:
            logger.error(f"Failed to delete portfolio {portfolio_id}: {e}")
            raise
    
    def get_trade_history(self, portfolio_id: str, 
                         start_date: Optional[datetime] = None,
                         end_date: Optional[datetime] = None) -> List[Trade]:
        """Get trade history for portfolio - pure data access."""
        try:
            self._ensure_connection()
            
            # Build SQL query with optional date filters
            query = """
                SELECT trade_id, symbol, quantity, price, side, timestamp
                FROM trades 
                WHERE portfolio_id = ?
            """
            params = [portfolio_id]
            
            if start_date:
                query += " AND timestamp >= ?"
                params.append(start_date)
            
            if end_date:
                query += " AND timestamp <= ?"
                params.append(end_date)
            
            query += " ORDER BY timestamp ASC"
            
            results = self._connection.execute(query, params).fetchall()
            
            # Convert database rows to domain objects
            trades = []
            for row in results:
                trade = Trade(
                    symbol=Symbol(value=row[1]),
                    quantity=Quantity(value=row[2]),
                    price=Price(value=Decimal(str(row[3]))),
                    side=PositionSide(row[4])
                )
                trades.append(trade)
            
            return trades
            
        except Exception as e:
            logger.error(f"Failed to get trade history for portfolio {portfolio_id}: {e}")
            return []
    
    def save_trade(self, portfolio_id: str, trade: Trade) -> None:
        """Save individual trade - pure data access."""
        try:
            self._ensure_connection()
            
            # Generate trade ID - could be improved with UUID
            import uuid
            trade_id = str(uuid.uuid4())
            
            # SQL insert - database concern only
            query = """
                INSERT INTO trades 
                (trade_id, portfolio_id, symbol, quantity, price, side, timestamp)
                VALUES (?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            """
            
            self._connection.execute(query, [
                trade_id,
                portfolio_id,
                trade.symbol.value,
                float(trade.quantity.value),
                float(trade.price.value),
                trade.side.value
            ])
            
            logger.debug(f"Trade saved for portfolio {portfolio_id}: {trade.symbol.value}")
            
        except Exception as e:
            logger.error(f"Failed to save trade for portfolio {portfolio_id}: {e}")
            raise
    
    def get_portfolio_value_history(self, portfolio_id: str,
                                  start_date: Optional[datetime] = None,
                                  end_date: Optional[datetime] = None) -> List[tuple[datetime, float]]:
        """Get portfolio value history - pure data access."""
        try:
            self._ensure_connection()
            
            # Build SQL query with optional date filters
            query = """
                SELECT timestamp, portfolio_value
                FROM portfolio_value_history 
                WHERE portfolio_id = ?
            """
            params = [portfolio_id]
            
            if start_date:
                query += " AND timestamp >= ?"
                params.append(start_date)
            
            if end_date:
                query += " AND timestamp <= ?"
                params.append(end_date)
            
            query += " ORDER BY timestamp ASC"
            
            results = self._connection.execute(query, params).fetchall()
            
            # Convert to list of tuples
            return [(row[0], float(row[1])) for row in results]
            
        except Exception as e:
            logger.error(f"Failed to get portfolio value history for {portfolio_id}: {e}")
            return []
    
    def save_portfolio_value(self, portfolio_id: str, timestamp: datetime, value: float) -> None:
        """Save portfolio value snapshot - pure data access."""
        try:
            self._ensure_connection()
            
            # SQL insert - database concern only
            query = """
                INSERT OR REPLACE INTO portfolio_value_history 
                (portfolio_id, timestamp, portfolio_value)
                VALUES (?, ?, ?)
            """
            
            self._connection.execute(query, [portfolio_id, timestamp, value])
            
        except Exception as e:
            logger.error(f"Failed to save portfolio value for {portfolio_id}: {e}")
            raise
    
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