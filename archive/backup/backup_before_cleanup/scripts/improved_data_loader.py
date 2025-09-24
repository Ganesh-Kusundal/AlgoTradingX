#!/usr/bin/python
# -*- coding: utf-8 -*-
# improved_data_loader.py - Improved data loader for all 372 symbols

import os
import sys
import click
import logging
import pandas as pd
from pathlib import Path
import glob
import duckdb
from typing import Optional, List
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

DUCKDB_DB_PATH = os.getenv('DUCKDB_DB_PATH', 'data/duckdb/ohlcv.db')

def load_single_symbol_to_duckdb(symbol: str, data_dir: Path, db_path: str) -> bool:
    """
    Load a single symbol to DuckDB database.
    
    Parameters:
    symbol - Stock symbol to load
    data_dir - Directory containing parquet files
    db_path - Path to DuckDB database
    
    Returns:
    True if successful, False otherwise
    """
    try:
        # Check if parquet file exists
        parquet_file = data_dir / f"{symbol}_minute.parquet"
        if not parquet_file.exists():
            logger.warning(f"Parquet file not found for {symbol}: {parquet_file}")
            return False
        
        # Connect to database
        conn = duckdb.connect(db_path)
        
        # Check if symbol already loaded
        existing_count = conn.execute(f"SELECT COUNT(*) FROM ohlcv WHERE symbol = '{symbol}'").fetchone()[0]
        if existing_count > 0:
            logger.info(f"Skipping {symbol} - already loaded ({existing_count:,} records)")
            conn.close()
            return True
        
        # Load data
        logger.info(f"Loading {symbol}...")
        inserted = conn.execute(f"""
            INSERT INTO ohlcv 
            SELECT * 
            FROM read_parquet('{parquet_file}')
            WHERE timestamp IS NOT NULL
        """).rowcount
        
        # Basic data quality check - remove obviously bad data
        if inserted > 0:
            deleted = conn.execute(f"""
                DELETE FROM ohlcv 
                WHERE symbol = '{symbol}' 
                AND (close <= 0 OR open <= 0 OR high <= 0 OR low <= 0 OR volume < 0)
            """).rowcount
            
            logger.info(f"Loaded {inserted:,} records for {symbol} (removed {deleted} bad records)")
        
        conn.commit()
        conn.close()
        return True
        
    except Exception as e:
        logger.error(f"Failed to load {symbol}: {e}")
        return False

def get_all_symbols(data_dir: Path) -> List[str]:
    """
    Get all symbols from parquet files in data directory.
    
    Parameters:
    data_dir - Directory containing parquet files
    
    Returns:
    List of symbol names
    """
    parquet_files = list(data_dir.glob("*_minute.parquet"))
    symbols = [f.stem.replace('_minute', '') for f in parquet_files]
    logger.info(f"Found {len(symbols)} symbols in data directory")
    return sorted(symbols)

def load_all_symbols_to_duckdb(db_path: str = DUCKDB_DB_PATH, data_dir: Path = None, 
                              symbols: Optional[List[str]] = None, max_workers: int = 4):
    """
    Load all minute Parquet files from data directory to DuckDB database.
    
    Parameters:
    db_path - Path to DuckDB database
    data_dir - Directory containing parquet files
    symbols - Specific symbols to load (if None, loads all)
    max_workers - Maximum number of concurrent workers
    
    Returns:
    Tuple of (successful_loads, failed_loads)
    """
    if data_dir is None:
        data_dir = Path('data')
    
    logger.info(f"=== IMPROVED DATA LOADER ===")
    logger.info(f"Database: {db_path}")
    logger.info(f"Data directory: {data_dir}")
    logger.info(f"Workers: {max_workers}")
    
    # Initialize database schema
    conn = duckdb.connect(db_path)
    conn.execute("""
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
    conn.close()
    
    # Get symbols to load
    if symbols:
        all_symbols = symbols
        logger.info(f"Loading {len(all_symbols)} specified symbols")
    else:
        all_symbols = get_all_symbols(data_dir)
        logger.info(f"Loading all {len(all_symbols)} symbols")
    
    # Track progress
    total_symbols = len(all_symbols)
    successful_loads = 0
    failed_loads = 0
    start_time = time.time()
    
    # Load symbols concurrently
    logger.info(f"Starting parallel loading of {total_symbols} symbols...")
    
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        # Submit all tasks
        future_to_symbol = {
            executor.submit(load_single_symbol_to_duckdb, symbol, data_dir, db_path): symbol 
            for symbol in all_symbols
        }
        
        # Process completed tasks
        for future in as_completed(future_to_symbol):
            symbol = future_to_symbol[future]
            try:
                success = future.result()
                if success:
                    successful_loads += 1
                else:
                    failed_loads += 1
            except Exception as e:
                logger.error(f"Exception loading {symbol}: {e}")
                failed_loads += 1
            
            # Log progress
            completed = successful_loads + failed_loads
            if completed % 10 == 0 or completed == total_symbols:
                elapsed = time.time() - start_time
                rate = completed / elapsed if elapsed > 0 else 0
                logger.info(f"Progress: {completed}/{total_symbols} symbols ({completed/total_symbols*100:.1f}%) - {rate:.1f} symbols/sec")
    
    # Create indexes for performance
    logger.info("Creating database indexes...")
    conn = duckdb.connect(db_path)
    conn.execute("CREATE INDEX IF NOT EXISTS idx_timestamp_symbol ON ohlcv (timestamp, symbol)")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_symbol ON ohlcv (symbol)")
    conn.close()
    
    # Report results
    end_time = time.time()
    duration = end_time - start_time
    
    logger.info("=== LOADING COMPLETE ===")
    logger.info(f"Duration: {duration:.1f} seconds")
    logger.info(f"Symbols processed: {total_symbols}")
    logger.info(f"Successful: {successful_loads}")
    logger.info(f"Failed: {failed_loads}")
    logger.info(f"Success rate: {successful_loads/total_symbols*100:.1f}%")
    logger.info(f"Loading rate: {total_symbols/duration:.1f} symbols/second")
    
    # Verify final database status
    verify_final_database_status(db_path)
    
    return successful_loads, failed_loads

def verify_final_database_status(db_path: str):
    """Verify the final status of the database."""
    logger.info("Verifying final database status...")
    
    conn = duckdb.connect(db_path)
    
    # Get total statistics
    total_records = conn.execute("SELECT COUNT(*) FROM ohlcv").fetchone()[0]
    unique_symbols = conn.execute("SELECT COUNT(DISTINCT symbol) FROM ohlcv").fetchone()[0]
    
    logger.info(f"Final database status:")
    logger.info(f"  ✓ Total records: {total_records:,}")
    logger.info(f"  ✓ Unique symbols: {unique_symbols}")
    
    # Sample symbols
    sample_symbols = conn.execute("SELECT DISTINCT symbol FROM ohlcv ORDER BY symbol LIMIT 10").fetchdf()
    if not sample_symbols.empty:
        logger.info(f"  ✓ Sample symbols: {', '.join(sample_symbols['symbol'].tolist())}")
    
    # Date range
    date_range = conn.execute("SELECT MIN(timestamp), MAX(timestamp) FROM ohlcv").fetchone()
    if date_range[0] and date_range[1]:
        logger.info(f"  ✓ Date range: {date_range[0][:10]} to {date_range[1][:10]}")
    
    conn.close()

@click.command()
@click.option('--dir', default='data', help='Directory containing minute Parquet files.')
@click.option('--symbols', multiple=True, help='Specific symbols to load (e.g., --symbols AXISBANK HDFCBANK). If none, loads all.')
@click.option('--db-path', default=DUCKDB_DB_PATH, help='Path to DuckDB database.')
@click.option('--workers', default=4, help='Number of concurrent workers.')
def load(dir: str, symbols: tuple, db_path: str, workers: int):
    """Load minute Parquet files from data directory to DuckDB database."""
    data_dir = Path(dir)
    if not data_dir.exists():
        logger.error(f"Data directory {dir} does not exist.")
        return 1
    
    try:
        successful, failed = load_all_symbols_to_duckdb(
            db_path=db_path,
            data_dir=data_dir,
            symbols=list(symbols) if symbols else None,
            max_workers=workers
        )
        
        if failed == 0:
            logger.info("🎉 ALL SYMBOLS LOADED SUCCESSFULLY!")
            return 0
        else:
            logger.warning(f"⚠️  Some symbols failed to load: {failed} failed out of {successful + failed} total")
            return 1
            
    except Exception as e:
        logger.error(f"❌ Fatal error during loading: {e}")
        return 1

if __name__ == '__main__':
    exit(load())