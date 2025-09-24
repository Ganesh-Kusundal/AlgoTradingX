#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""DuckDB implementation of repositories."""

from typing import List, Optional, Dict, Any, Sequence
from datetime import datetime
import duckdb
import logging
from decimal import Decimal
from ..core.repository import (
    MarketDataRepository, TradeRepository,
    PositionRepository, UnitOfWork
)
from ..core.exceptions import DatabaseError
from ..core.financial import Money

logger = logging.getLogger(__name__)

def _row_to_dict(row: Sequence, columns: Sequence[str]) -> Dict[str, Any]:
    """Convert a DuckDB row tuple to a dictionary using column names."""
    return dict(zip(columns, row))

class DuckDBMarketDataRepository(MarketDataRepository):
    """DuckDB implementation of market data repository."""
    def __init__(self, connection: duckdb.DuckDBPyConnection):
        self.conn = connection
        self._ensure_table()
    
    def _ensure_table(self):
        """Ensure market data table exists."""
        try:
            self.conn.execute("""
                CREATE SEQUENCE IF NOT EXISTS market_data_id_seq;
                CREATE TABLE IF NOT EXISTS market_data (
                    id BIGINT DEFAULT nextval('market_data_id_seq'),
                    symbol VARCHAR,
                    timestamp TIMESTAMP,
                    open DOUBLE,
                    high DOUBLE,
                    low DOUBLE,
                    close DOUBLE,
                    volume BIGINT
                )
            """)
        except Exception as e:
            raise DatabaseError(f"Failed to create market data table: {str(e)}", "CREATE")
    
    def get(self, id: str) -> Optional[Dict[str, Any]]:
        """Get market data by ID."""
        try:
            result = self.conn.execute("""
                SELECT * FROM market_data WHERE id = ?
            """, [id])
            row = result.fetchone()
            columns = [desc[0] for desc in result.description]
            return _row_to_dict(row, columns) if row else None
        except Exception as e:
            raise DatabaseError(f"Failed to get market data: {str(e)}", "SELECT")
    
    def get_all(self) -> List[Dict[str, Any]]:
        """Get all market data."""
        try:
            result = self.conn.execute("""
                SELECT * FROM market_data ORDER BY timestamp DESC
            """)
            columns = [desc[0] for desc in result.description]
            return [_row_to_dict(row, columns) for row in result.fetchall()]
        except Exception as e:
            raise DatabaseError(f"Failed to get all market data: {str(e)}", "SELECT")
    
    def add(self, entity: Dict[str, Any]) -> None:
        """Add new market data."""
        try:
            self.conn.execute("""
                INSERT INTO market_data (
                    symbol, timestamp, open, high, low, close, volume
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """, [
                entity['symbol'],
                entity['timestamp'],
                entity['open'],
                entity['high'],
                entity['low'],
                entity['close'],
                entity['volume']
            ])
        except Exception as e:
            raise DatabaseError(f"Failed to add market data: {str(e)}", "INSERT")
    
    def update(self, entity: Dict[str, Any]) -> None:
        """Update market data."""
        try:
            self.conn.execute("""
                UPDATE market_data 
                SET open = ?, high = ?, low = ?, close = ?, volume = ?
                WHERE symbol = ? AND timestamp = ?
            """, [
                entity['open'],
                entity['high'],
                entity['low'],
                entity['close'],
                entity['volume'],
                entity['symbol'],
                entity['timestamp']
            ])
        except Exception as e:
            raise DatabaseError(f"Failed to update market data: {str(e)}", "UPDATE")
    
    def delete(self, id: str) -> None:
        """Delete market data by ID."""
        try:
            self.conn.execute("""
                DELETE FROM market_data WHERE id = ?
            """, [id])
        except Exception as e:
            raise DatabaseError(f"Failed to delete market data: {str(e)}", "DELETE")
    
    def get_data_range(self, symbol: str, start_date: datetime,
                      end_date: datetime) -> List[Dict[str, Any]]:
        """Get market data for date range."""
        try:
            result = self.conn.execute("""
                SELECT * FROM market_data
                WHERE symbol = ?
                AND timestamp BETWEEN ? AND ?
                ORDER BY timestamp
            """, [symbol, start_date, end_date])
            columns = [desc[0] for desc in result.description]
            return [_row_to_dict(row, columns) for row in result.fetchall()]
        except Exception as e:
            raise DatabaseError(f"Failed to get data range: {str(e)}", "SELECT")
    
    def get_latest_price(self, symbol: str) -> Optional[float]:
        """Get latest price for symbol."""
        try:
            result = self.conn.execute("""
                SELECT close FROM market_data 
                WHERE symbol = ?
                ORDER BY timestamp DESC
                LIMIT 1
            """, [symbol]).fetchone()
            return float(result[0]) if result else None
        except Exception as e:
            raise DatabaseError(f"Failed to get latest price: {str(e)}", "SELECT")

class DuckDBTradeRepository(TradeRepository):
    """DuckDB implementation of trade repository."""
    def __init__(self, connection: duckdb.DuckDBPyConnection):
        self.conn = connection
        self._ensure_table()
    
    def _ensure_table(self):
        """Ensure trades table exists."""
        try:
            self.conn.execute("""
                CREATE SEQUENCE IF NOT EXISTS trades_id_seq;
                CREATE TABLE IF NOT EXISTS trades (
                    id BIGINT DEFAULT nextval('trades_id_seq'),
                    symbol VARCHAR,
                    timestamp TIMESTAMP,
                    quantity INTEGER,
                    price DOUBLE,
                    side VARCHAR
                )
            """)
        except Exception as e:
            raise DatabaseError(f"Failed to create trades table: {str(e)}", "CREATE")
    
    def get(self, id: str) -> Optional[Dict[str, Any]]:
        """Get trade by ID."""
        try:
            result = self.conn.execute("""
                SELECT * FROM trades WHERE id = ?
            """, [id])
            row = result.fetchone()
            if not row:
                return None
            columns = [desc[0] for desc in result.description()]
            trade_dict = _row_to_dict(row, columns)
            return self._convert_to_trade_dict(trade_dict)
        except Exception as e:
            raise DatabaseError(f"Failed to get trade: {str(e)}", "SELECT")
    
    def get_all(self) -> List[Dict[str, Any]]:
        """Get all trades."""
        try:
            result = self.conn.execute("""
                SELECT * FROM trades ORDER BY timestamp DESC
            """)
            columns = [desc[0] for desc in result.description]
            trades = [_row_to_dict(row, columns) for row in result.fetchall()]
            return [self._convert_to_trade_dict(trade) for trade in trades]
        except Exception as e:
            raise DatabaseError(f"Failed to get all trades: {str(e)}", "SELECT")
    
    def add(self, entity: Dict[str, Any]) -> None:
        """Add new trade."""
        try:
            self.conn.execute("""
                INSERT INTO trades (
                    symbol, timestamp, quantity, price, side
                ) VALUES (?, ?, ?, ?, ?)
            """, [
                entity['symbol'],
                entity['timestamp'],
                entity['quantity'],
                float(entity['price'].amount),
                entity['side']
            ])
        except Exception as e:
            raise DatabaseError(f"Failed to add trade: {str(e)}", "INSERT")
    
    def update(self, entity: Dict[str, Any]) -> None:
        """Update trade."""
        try:
            self.conn.execute("""
                UPDATE trades 
                SET quantity = ?, price = ?, side = ?
                WHERE id = ?
            """, [
                entity['quantity'],
                float(entity['price'].amount),
                entity['side'],
                entity['id']
            ])
        except Exception as e:
            raise DatabaseError(f"Failed to update trade: {str(e)}", "UPDATE")
    
    def delete(self, id: str) -> None:
        """Delete trade by ID."""
        try:
            self.conn.execute("DELETE FROM trades WHERE id = ?", [id])
        except Exception as e:
            raise DatabaseError(f"Failed to delete trade: {str(e)}", "DELETE")
    
    def get_trades_by_symbol(self, symbol: str) -> List[Dict[str, Any]]:
        """Get all trades for a symbol."""
        try:
            result = self.conn.execute("""
                SELECT * FROM trades
                WHERE symbol = ?
                ORDER BY timestamp DESC
            """, [symbol])
            columns = [desc[0] for desc in result.description]
            trades = [_row_to_dict(row, columns) for row in result.fetchall()]
            return [self._convert_to_trade_dict(trade) for trade in trades]
        except Exception as e:
            raise DatabaseError(f"Failed to get trades by symbol: {str(e)}", "SELECT")
    
    def get_trades_by_date_range(self, start_date: datetime,
                               end_date: datetime) -> List[Dict[str, Any]]:
        """Get trades within date range."""
        try:
            result = self.conn.execute("""
                SELECT * FROM trades
                WHERE timestamp BETWEEN ? AND ?
                ORDER BY timestamp
            """, [start_date, end_date])
            columns = [desc[0] for desc in result.description]
            trades = [_row_to_dict(row, columns) for row in result.fetchall()]
            return [self._convert_to_trade_dict(trade) for trade in trades]
        except Exception as e:
            raise DatabaseError(f"Failed to get trades by date range: {str(e)}", "SELECT")
    
    def _convert_to_trade_dict(self, row: Dict[str, Any]) -> Dict[str, Any]:
        """Convert DB row to trade dictionary with Money objects."""
        if 'price' in row:
            row['price'] = Money(Decimal(str(row['price'])))
        return row

class DuckDBPositionRepository(PositionRepository):
    """DuckDB implementation of position repository."""
    def __init__(self, connection: duckdb.DuckDBPyConnection):
        self.conn = connection
        self._ensure_table()
    
    def _ensure_table(self):
        """Ensure positions table exists."""
        try:
            self.conn.execute("""
                CREATE SEQUENCE IF NOT EXISTS positions_id_seq;
                CREATE TABLE IF NOT EXISTS positions (
                    id BIGINT DEFAULT nextval('positions_id_seq'),
                    symbol VARCHAR,
                    quantity INTEGER,
                    average_price DOUBLE,
                    last_updated TIMESTAMP
                )
            """)
        except Exception as e:
            raise DatabaseError(f"Failed to create positions table: {str(e)}", "CREATE")
    
    def get(self, id: str) -> Optional[Dict[str, Any]]:
        """Get position by ID."""
        try:
            result = self.conn.execute("""
                SELECT * FROM positions WHERE id = ?
            """, [id])
            row = result.fetchone()
            if not row:
                return None
            columns = [desc[0] for desc in result.description()]
            position_dict = _row_to_dict(row, columns)
            return self._convert_to_position_dict(position_dict)
        except Exception as e:
            raise DatabaseError(f"Failed to get position: {str(e)}", "SELECT")
    
    def get_all(self) -> List[Dict[str, Any]]:
        """Get all positions."""
        try:
            result = self.conn.execute("""
                SELECT * FROM positions
            """)
            columns = [desc[0] for desc in result.description]
            positions = [_row_to_dict(row, columns) for row in result.fetchall()]
            return [self._convert_to_position_dict(pos) for pos in positions]
        except Exception as e:
            raise DatabaseError(f"Failed to get all positions: {str(e)}", "SELECT")
    
    def add(self, entity: Dict[str, Any]) -> None:
        """Add new position."""
        try:
            self.conn.execute("""
                INSERT INTO positions (
                    symbol, quantity, average_price, last_updated
                ) VALUES (?, ?, ?, CURRENT_TIMESTAMP)
            """, [
                entity['symbol'],
                entity['quantity'],
                float(entity['average_price'].amount)
            ])
        except Exception as e:
            raise DatabaseError(f"Failed to add position: {str(e)}", "INSERT")
    
    def update(self, entity: Dict[str, Any]) -> None:
        """Update position."""
        try:
            self.conn.execute("""
                UPDATE positions 
                SET quantity = ?, average_price = ?, last_updated = CURRENT_TIMESTAMP
                WHERE symbol = ?
            """, [
                entity['quantity'],
                float(entity['average_price'].amount),
                entity['symbol']
            ])
        except Exception as e:
            raise DatabaseError(f"Failed to update position: {str(e)}", "UPDATE")
    
    def delete(self, id: str) -> None:
        """Delete position by ID."""
        try:
            self.conn.execute("DELETE FROM positions WHERE id = ?", [id])
        except Exception as e:
            raise DatabaseError(f"Failed to delete position: {str(e)}", "DELETE")
    
    def get_position(self, symbol: str) -> Optional[Dict[str, Any]]:
        """Get current position for symbol."""
        try:
            result = self.conn.execute("""
                SELECT * FROM positions WHERE symbol = ?
            """, [symbol])
            row = result.fetchone()
            if not row:
                return None
            columns = [desc[0] for desc in result.description]
            position_dict = _row_to_dict(row, columns)
            return self._convert_to_position_dict(position_dict)
        except Exception as e:
            raise DatabaseError(f"Failed to get position by symbol: {str(e)}", "SELECT")
    
    def get_all_positions(self) -> Dict[str, Dict[str, Any]]:
        """Get all current positions."""
        try:
            result = self.conn.execute("""
                SELECT * FROM positions
            """)
            columns = [desc[0] for desc in result.description]
            positions = [_row_to_dict(row, columns) for row in result.fetchall()]
            return {
                pos['symbol']: self._convert_to_position_dict(pos)
                for pos in positions
            }
        except Exception as e:
            raise DatabaseError(f"Failed to get all positions: {str(e)}", "SELECT")
    
    def _convert_to_position_dict(self, row: Dict[str, Any]) -> Dict[str, Any]:
        """Convert DB row to position dictionary with Money objects."""
        if 'average_price' in row:
            row['average_price'] = Money(Decimal(str(row['average_price'])))
        return row

class DuckDBUnitOfWork(UnitOfWork):
    """DuckDB implementation of Unit of Work pattern."""
    def __init__(self, db_path: str):
        super().__init__()
        self.db_path = db_path
        self._conn = None  # Connection cache
        self._market_data_repo = None
        self._trade_repo = None
        self._position_repo = None
        
    @property
    def conn(self):
        """Get cached connection or create new one."""
        if not self._conn:
            self._conn = duckdb.connect(self.db_path)
        return self._conn
        
    def __enter__(self):
        """Start transaction and initialize repositories."""
        try:
            self.conn.begin()
            
            self._market_data_repo = DuckDBMarketDataRepository(self.conn)
            self._trade_repo = DuckDBTradeRepository(self.conn)
            self._position_repo = DuckDBPositionRepository(self.conn)
            
            return super().__enter__()
        except Exception as e:
            raise DatabaseError(f"Failed to start transaction: {str(e)}", "TRANSACTION")
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """End transaction."""
        try:
            super().__exit__(exc_type, exc_val, exc_tb)
        finally:
            # Don't close connection here to maintain state between context uses
            pass
            
    def close(self):
        """Explicitly close the connection when done with the unit of work."""
        if self._conn:
            self._conn.close()
            self._conn = None
    
    def commit(self):
        """Commit transaction."""
        try:
            self.conn.commit()
        except Exception as e:
            raise DatabaseError(f"Failed to commit transaction: {str(e)}", "TRANSACTION")
    
    def rollback(self):
        """Rollback transaction."""
        try:
            self.conn.rollback()
        except Exception as e:
            raise DatabaseError(f"Failed to rollback transaction: {str(e)}", "TRANSACTION")