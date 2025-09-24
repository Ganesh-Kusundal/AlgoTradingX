#!/usr/bin/python
# -*- coding: utf-8 -*-
# database_manager.py - Improved database manager with better error handling

import duckdb
import logging

logger = logging.getLogger(__name__)

class DatabaseManager:
    def __init__(self, db_path: str = 'data/duckdb/ohlcv.db'):
        self.db_path = db_path
        self.conn = None
    
    def connect(self):
        """Establish connection to DuckDB database."""
        try:
            self.conn = duckdb.connect(self.db_path)
            logger.info(f"Connected to DuckDB at {self.db_path}")
            return self.conn
        except Exception as e:
            logger.error(f"Failed to connect to DuckDB: {e}")
            raise
    
    def initialize_schema(self):
        """Initialize database schema."""
        if not self.conn:
            self.connect()
            
        # Create main table
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS ohlcv (
                symbol STRING,
                timestamp TIMESTAMP,
                open DOUBLE,
                high DOUBLE,
                low DOUBLE,
                close DOUBLE,
                volume DOUBLE
            )
        """)
        
        # Create indexes
        self.conn.execute("CREATE INDEX IF NOT EXISTS idx_timestamp_symbol ON ohlcv (timestamp, symbol)")
        self.conn.execute("CREATE INDEX IF NOT EXISTS idx_symbol ON ohlcv (symbol)")
        
        logger.info("Database schema initialized")
    
    def load_parquet_data(self, parquet_path: str, symbol: str) -> int:
        """
        Load data from parquet file to database.
        
        Args:
            parquet_path: Path to parquet file
            symbol: Stock symbol
            
        Returns:
            Number of rows loaded
        """
        if not self.conn:
            self.connect()
            
        try:
            # Insert data from parquet
            self.conn.execute(f"""
                INSERT INTO ohlcv 
                SELECT * 
                FROM read_parquet('{parquet_path}')
                WHERE timestamp IS NOT NULL
            """)
            
            # Get row count (workaround for DuckDB rowcount issue)
            row_count = self.conn.execute(f"""
                SELECT COUNT(*) FROM read_parquet('{parquet_path}')
                WHERE timestamp IS NOT NULL
            """).fetchone()[0]
            
            logger.info(f"Loaded {row_count} rows for {symbol}")
            return row_count
            
        except Exception as e:
            logger.error(f"Failed to load data for {symbol}: {e}")
            raise
    
    def create_analytical_views(self):
        """Create materialized views for common analytical queries."""
        if not self.conn:
            self.connect()
            
        # Daily OHLCV view
        self.conn.execute("""
            CREATE OR REPLACE VIEW daily_ohlcv AS
            SELECT 
                symbol,
                DATE_TRUNC('day', timestamp) as date,
                FIRST(open ORDER BY timestamp) as open,
                MAX(high) as high,
                MIN(low) as low,
                LAST(close ORDER BY timestamp) as close,
                SUM(volume) as volume
            FROM ohlcv 
            GROUP BY symbol, DATE_TRUNC('day', timestamp)
        """)
        
        # Weekly OHLCV view
        self.conn.execute("""
            CREATE OR REPLACE VIEW weekly_ohlcv AS
            SELECT 
                symbol,
                DATE_TRUNC('week', date) as week,
                FIRST(open ORDER BY date) as open,
                MAX(high) as high,
                MIN(low) as low,
                LAST(close ORDER BY date) as close,
                SUM(volume) as volume
            FROM daily_ohlcv
            GROUP BY symbol, DATE_TRUNC('week', date)
        """)
        
        logger.info("Analytical views created")
    
    def get_data_quality_report(self) -> dict:
        """Generate data quality report."""
        if not self.conn:
            self.connect()
            
        report = {}
        
        # Total records
        total_records = self.conn.execute("SELECT COUNT(*) FROM ohlcv").fetchone()[0]
        report['total_records'] = total_records
        
        # Unique symbols
        unique_symbols = self.conn.execute("SELECT COUNT(DISTINCT symbol) FROM ohlcv").fetchone()[0]
        report['unique_symbols'] = unique_symbols
        
        # Date range
        date_range = self.conn.execute("""
            SELECT MIN(timestamp), MAX(timestamp) 
            FROM ohlcv
        """).fetchone()
        report['date_range'] = {
            'start': date_range[0],
            'end': date_range[1]
        }
        
        # Data quality issues
        quality_issues = self.conn.execute("""
            SELECT COUNT(*) as issues
            FROM ohlcv 
            WHERE close <= 0 OR open <= 0 OR high <= 0 OR low <= 0 OR volume < 0
        """).fetchone()[0]
        report['quality_issues'] = quality_issues
        
        return report
    
    def close(self):
        """Close database connection."""
        if self.conn:
            self.conn.close()
            self.conn = None
            logger.info("Database connection closed")