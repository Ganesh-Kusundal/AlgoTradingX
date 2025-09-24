import duckdb
import pandas as pd
import os
import logging
from pathlib import Path
logger = logging.getLogger(__name__)


_conn = None
_db_path = None

def init_db(db_path: str = None):
    """
    Initialize connection to the clean production database.
    
    Args:
        db_path: Path to database file (defaults to robust_ohlcv.db)
    """
    global _conn, _db_path
    
    if db_path is None:
        # Use the full loaded database first
        db_path = Path("data/duckdb/ohlcv_full.db")
        if not db_path.exists():
            # Fallback to robust database
            db_path = Path("data/duckdb/robust_ohlcv.db")
            if not db_path.exists():
                # Final fallback to main database
                db_path = Path("data/duckdb/ohlcv.db")
    
    _db_path = str(db_path)
    
    if not os.path.exists(_db_path):
        raise FileNotFoundError(f"Database file not found: {_db_path}")
    
    # Connect to database
    _conn = duckdb.connect(_db_path)
    logger.info(f"DuckDB connection initialized to {_db_path}")
    return _conn

def create_connection(db_path: str = None):
    """Compatibility wrapper expected by some modules/tests."""
    return init_db(db_path)

def _is_connection_open():
    """
    Check if the database connection is open and valid.
    
    Returns:
        bool: True if connection is open, False otherwise
    """
    global _conn
    if _conn is None:
        return False
    try:
        # Try a simple query to check if connection is alive
        _conn.execute("SELECT 1")
        return True
    except:
        return False

def close_db():
    """
    Close the database connection.
    """
    global _conn
    if _conn is not None:
        try:
            _conn.close()
            logger.info("DuckDB connection closed")
        except Exception as e:
            logger.error(f"Error closing database connection: {e}")
        finally:
            _conn = None

def query_data(sql: str) -> pd.DataFrame:
    """
    Execute SQL query on the production database.
    
    Args:
        sql: SQL query to execute
        
    Returns:
        DataFrame with query results
    """
    global _conn
    
    # Check if we need to initialize or reopen the connection
    if _conn is None or not _is_connection_open():
        if _conn is not None and not _is_connection_open():
            logger.warning("Database connection was closed, reopening")
        init_db(_db_path)
    
    try:
        result = _conn.execute(sql).fetchdf()
        logger.debug(f"Query executed successfully: {sql[:100]}")
        return result
    except Exception as e:
        logger.error(f"Query failed: {e}, SQL: {sql[:200]}")
        raise

def get_symbols() -> list:
    """
    Get list of all symbols in the database.
    
    Returns:
        List of symbol names
    """
    df = query_data("SELECT DISTINCT symbol FROM ohlcv ORDER BY symbol")
    return df['symbol'].tolist()

def get_symbol_info(symbol: str) -> dict:
    """
    Get information about a specific symbol.
    
    Args:
        symbol: Stock symbol
        
    Returns:
        Dictionary with symbol information
    """
    df = query_data(f"""
        SELECT
            COUNT(*) as record_count,
            MIN(timestamp) as first_date,
            MAX(timestamp) as last_date,
            AVG(volume) as avg_volume,
            MIN(close) as min_price,
            MAX(close) as max_price
        FROM ohlcv
        WHERE symbol = '{symbol}'
    """)
    
    if df.empty:
        return {}
    
    row = df.iloc[0]
    return {
        'symbol': symbol,
        'record_count': row['record_count'],
        'first_date': str(row['first_date'])[:10],
        'last_date': str(row['last_date'])[:10],
        'avg_volume': row['avg_volume'],
        'min_price': row['min_price'],
        'max_price': row['max_price']
    }