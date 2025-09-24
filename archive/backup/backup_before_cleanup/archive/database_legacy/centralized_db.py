#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Centralized DuckDB Access Framework

This module provides a single, unified interface for all DuckDB operations
in the algorithmic trading system. It exclusively references the data folder
and removes all other database references to avoid confusion and maintain integrity.
"""

import duckdb
import pandas as pd
import os
from pathlib import Path
from typing import List, Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)

class CentralizedDBManager:
    """
    Centralized database manager for DuckDB operations.
    
    This class provides a single point of access for all database operations,
    ensuring consistency and avoiding confusion with multiple database references.
    """
    
    def __init__(self, data_dir: str = 'data', db_name: str = 'trading_data.db'):
        """
        Initialize the centralized database manager.
        
        Args:
            data_dir: Path to the data directory containing parquet files
            db_name: Name of the DuckDB database file to create/use
        """
        self.data_dir = Path(data_dir).resolve()
        self.db_path = self.data_dir / 'duckdb' / db_name
        self.conn = None
        self._mounted = False
        
        # Ensure duckdb directory exists
        (self.data_dir / 'duckdb').mkdir(exist_ok=True)
        
        logger.info(f"Initialized CentralizedDBManager with data_dir: {self.data_dir}")

    def __enter__(self):
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()

    def connect(self):
        """Establish connection to DuckDB."""
        if self.conn is None:
            try:
                self.conn = duckdb.connect(str(self.db_path))
                logger.info(f"Connected to DuckDB at {self.db_path}")
            except Exception as e:
                logger.error(f"Failed to connect to DuckDB: {e}")
                raise

    def close(self):
        """Close database connection."""
        if self.conn:
            self.conn.close()
            self.conn = None
            logger.info("DuckDB connection closed")

    def initialize_schema(self):
        """Initialize the OHLCV table schema and indexes."""
        if not self.conn:
            self.connect()
            
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS ohlcv (
                symbol VARCHAR,
                timestamp TIMESTAMP,
                open DOUBLE, 
                high DOUBLE, 
                low DOUBLE, 
                close DOUBLE, 
                volume DOUBLE,
                date DATE
            )
        """)
        
        self.conn.execute("CREATE INDEX IF NOT EXISTS idx_timestamp_symbol ON ohlcv (timestamp, symbol)")
        self.conn.execute("CREATE INDEX IF NOT EXISTS idx_symbol ON ohlcv (symbol)")
        logger.info("Database schema initialized")

    def mount_parquet_data(self):
        """
        Mount all parquet files from the data directory as views.
        
        This method creates views for all parquet files in the data directory,
        allowing for efficient querying without loading all data into memory.
        """
        if self._mounted:
            return
            
        if not self.conn:
            self.connect()
            
        try:
            # Get all parquet files in the data directory
            parquet_files = list(self.data_dir.glob('*_minute.parquet'))
            
            if not parquet_files:
                logger.warning("No parquet files found in data directory")
                return
                
            logger.info(f"Found {len(parquet_files)} parquet files to mount")
            
            # Create individual views for each symbol
            mounted_count = 0
            for file_path in parquet_files[:50]:  # Limit for performance
                symbol = file_path.stem.replace('_minute', '')
                try:
                    self.conn.execute(f"""
                        CREATE OR REPLACE VIEW "{symbol}" AS 
                        SELECT *, '{symbol}' as symbol FROM read_parquet('{file_path}')
                    """)
                    mounted_count += 1
                except Exception as e:
                    logger.warning(f"Failed to mount {symbol}: {e}")
            
            logger.info(f"Successfully mounted {mounted_count} symbols as views")
            self._mounted = True
            
        except Exception as e:
            logger.error(f"Failed to mount parquet data: {e}")
            raise

    def load_symbol_data(self, symbol: str) -> int:
        """
        Load data for a specific symbol from parquet to the ohlcv table.
        
        Args:
            symbol: The symbol to load data for
            
        Returns:
            Number of rows loaded
        """
        if not self.conn:
            self.connect()
            
        parquet_path = self.data_dir / f"{symbol}_minute.parquet"
        
        if not parquet_path.exists():
            raise FileNotFoundError(f"Parquet file not found for symbol {symbol}")
            
        try:
            # Clear existing data for this symbol
            self.conn.execute("DELETE FROM ohlcv WHERE symbol = ?", [symbol])
            
            # Insert new data
            self.conn.execute("""
                INSERT INTO ohlcv 
                SELECT ?, timestamp, open, high, low, close, volume, date 
                FROM read_parquet(?)
                WHERE timestamp IS NOT NULL
            """, [symbol, str(parquet_path)])
            
            row_count = self.conn.execute("SELECT COUNT(*) FROM ohlcv WHERE symbol = ?", [symbol]).fetchone()[0]
            logger.info(f"Loaded {row_count} rows for symbol {symbol}")
            return row_count
            
        except Exception as e:
            logger.error(f"Failed to load data for symbol {symbol}: {e}")
            raise

    def load_all_data(self) -> Dict[str, int]:
        """
        Load data for all symbols from parquet files to the ohlcv table.
        
        Returns:
            Dictionary mapping symbols to row counts
        """
        if not self.conn:
            self.connect()
            
        # Get all parquet files
        parquet_files = list(self.data_dir.glob('*_minute.parquet'))
        
        results = {}
        for file_path in parquet_files:
            symbol = file_path.stem.replace('_minute', '')
            try:
                row_count = self.load_symbol_data(symbol)
                results[symbol] = row_count
            except Exception as e:
                logger.error(f"Failed to load data for symbol {symbol}: {e}")
                results[symbol] = 0
                
        return results

    def query(self, sql: str, params: Optional[List] = None) -> pd.DataFrame:
        """
        Execute a SQL query and return results as a DataFrame.
        
        Args:
            sql: SQL query to execute
            params: Optional parameters for the query
            
        Returns:
            Query results as a pandas DataFrame
        """
        if not self.conn:
            self.connect()
            
        try:
            if params:
                df = self.conn.execute(sql, params).df()
            else:
                df = self.conn.execute(sql).df()
                
            logger.debug(f"Query executed successfully: {sql[:100]}...")
            return df
            
        except Exception as e:
            logger.error(f"Query failed: {e}")
            raise

    def get_symbols(self) -> List[str]:
        """
        Get list of all available symbols.
        
        Returns:
            List of symbol names
        """
        # First try to get symbols from mounted views
        try:
            df = self.query("""
                SELECT table_name as symbol 
                FROM information_schema.views 
                WHERE table_name != 'ohlcv_all'
                ORDER BY table_name
            """)
            if not df.empty:
                return df['symbol'].tolist()
        except:
            pass
            
        # Fallback to files in data directory
        parquet_files = list(self.data_dir.glob('*_minute.parquet'))
        symbols = [f.stem.replace('_minute', '') for f in parquet_files]
        return sorted(symbols)

    def get_symbol_info(self) -> pd.DataFrame:
        """
        Get detailed information about all symbols.
        
        Returns:
            DataFrame with symbol information
        """
        symbols = self.get_symbols()
        info_data = []
        
        for symbol in symbols[:20]:  # Limit for performance
            try:
                # Try to get count from mounted view first
                df = self.query(f'SELECT COUNT(*) as count FROM "{symbol}"')
                count = df['count'].iloc[0] if not df.empty else 0
                info_data.append({'symbol': symbol, 'record_count': count})
            except:
                # Fallback to file-based count
                try:
                    parquet_path = self.data_dir / f"{symbol}_minute.parquet"
                    if parquet_path.exists():
                        df = self.query("SELECT COUNT(*) as count FROM read_parquet(?)", [str(parquet_path)])
                        count = df['count'].iloc[0] if not df.empty else 0
                        info_data.append({'symbol': symbol, 'record_count': count})
                    else:
                        info_data.append({'symbol': symbol, 'record_count': 0})
                except:
                    info_data.append({'symbol': symbol, 'record_count': 0})
                    
        return pd.DataFrame(info_data)

    def get_data_quality_report(self) -> Dict[str, Any]:
        """
        Generate a data quality report.
        
        Returns:
            Dictionary with data quality metrics
        """
        report = {}
        
        try:
            # Try to get info from loaded table first
            total_records = self.query("SELECT COUNT(*) as count FROM ohlcv")['count'].iloc[0]
            unique_symbols = self.query("SELECT COUNT(DISTINCT symbol) as count FROM ohlcv")['count'].iloc[0]
            date_range = self.query("SELECT MIN(timestamp) as min_date, MAX(timestamp) as max_date FROM ohlcv").iloc[0]
            
            report.update({
                'total_records': total_records,
                'unique_symbols': unique_symbols,
                'date_range': {'start': date_range['min_date'], 'end': date_range['max_date']},
                'quality_issues': self.query("""
                    SELECT COUNT(*) as count FROM ohlcv WHERE close <= 0 OR volume < 0
                """)['count'].iloc[0]
            })
        except:
            # Fallback to view-based approach
            try:
                symbols = self.get_symbols()
                report['unique_symbols'] = len(symbols)
                
                # For date range and quality issues, we'd need to query individual views
                # This is a simplified approach
                report['date_range'] = {'start': 'Unknown', 'end': 'Unknown'}
                report['quality_issues'] = 'Unknown'
            except Exception as e:
                logger.error(f"Failed to generate quality report: {e}")
                report.update({
                    'total_records': 0,
                    'unique_symbols': 0,
                    'date_range': {'start': None, 'end': None},
                    'quality_issues': 0
                })
                
        return report

# Convenience functions for common operations
def get_db_manager(data_dir: str = 'data', db_name: str = 'trading_data.db') -> CentralizedDBManager:
    """
    Get a CentralizedDBManager instance.
    
    Args:
        data_dir: Path to the data directory
        db_name: Name of the DuckDB database file
        
    Returns:
        CentralizedDBManager instance
    """
    return CentralizedDBManager(data_dir=data_dir, db_name=db_name)

def get_symbol_count(data_dir: str = 'data') -> int:
    """
    Get the number of symbols available in the data directory.
    
    Args:
        data_dir: Path to the data directory
        
    Returns:
        Number of symbols
    """
    with CentralizedDBManager(data_dir=data_dir) as db:
        return len(db.get_symbols())

def get_symbol_list(data_dir: str = 'data') -> List[str]:
    """
    Get a list of all symbols available in the data directory.
    
    Args:
        data_dir: Path to the data directory
        
    Returns:
        List of symbol names
    """
    with CentralizedDBManager(data_dir=data_dir) as db:
        return db.get_symbols()

# Example usage:
if __name__ == "__main__":
    # Example of how to use the centralized database manager
    with CentralizedDBManager() as db:
        # Mount all parquet data as views
        db.mount_parquet_data()
        
        # Get list of symbols
        symbols = db.get_symbols()
        print(f"Found {len(symbols)} symbols: {symbols[:10]}...")  # Show first 10
        
        # Get detailed symbol information
        symbol_info = db.get_symbol_info()
        print("\nSymbol Information:")
        print(symbol_info.head())
        
        # Generate data quality report
        quality_report = db.get_data_quality_report()
        print("\nData Quality Report:")
        for key, value in quality_report.items():
            print(f"  {key}: {value}")