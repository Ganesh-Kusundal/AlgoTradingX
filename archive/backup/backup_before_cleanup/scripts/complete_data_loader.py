#!/usr/bin/python
# -*- coding: utf-8 -*-
# complete_data_loader.py - Fixed complete data loader for all symbols

import os
import click
import logging
import pandas as pd
from pathlib import Path
import glob
import duckdb
from typing import Optional, List
import time

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

DUCKDB_DB_PATH = os.getenv('DUCKDB_DB_PATH', 'data/duckdb/ohlcv.db')

def load_all_symbols_to_duckdb(db_path: str = DUCKDB_DB_PATH, data_dir: Path = None, symbols: Optional[List[str]] = None):
    """
    Load all minute Parquet files from data directory to DuckDB database.
    This is a fixed version that works with all 372+ symbols.
    
    Parameters:
    db_path - Path to DuckDB database
    data_dir - Directory containing parquet files
    symbols - Specific symbols to load (if None, loads all)
    """
    if data_dir is None:
        data_dir = Path('../data')  # Default to parent data directory
    
    logger.info(f"=== STARTING COMPLETE DATA LOADER ===")
    logger.info(f"Database: {db_path}")
    logger.info(f"Data directory: {data_dir}")
    
    # Connect to database
    conn = duckdb.connect(db_path)
    
    # Create ohlcv table if not exists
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
    
    # Get all parquet files or specified symbols
    if symbols:
        parquet_files = [data_dir / f"{s}_minute.parquet" for s in symbols]
        logger.info(f"Loading {len(parquet_files)} specified symbols")
    else:
        # Get all parquet files
        parquet_files = list(data_dir.glob("*_minute.parquet"))
        logger.info(f"Found {len(parquet_files)} parquet files to process")
    
    # Track progress
    total_files = len(parquet_files)
    successful_loads = 0
    failed_loads = 0
    start_time = time.time()
    
    # Process each file
    for i, parquet_file in enumerate(parquet_files, 1):
        if not parquet_file.exists():
            logger.warning(f"Skipping non-existent file: {parquet_file}")
            failed_loads += 1
            continue
            
        try:
            # Extract symbol name
            symbol = parquet_file.stem.replace('_minute', '')
            
            # Check if already loaded
            existing_count = conn.execute(f"SELECT COUNT(*) FROM ohlcv WHERE symbol = '{symbol}'").fetchone()[0]
            if existing_count > 0:
                logger.info(f"  [{i}/{total_files}] Skipping {symbol} - already loaded ({existing_count:,} records)")
                successful_loads += 1
                continue
            
            # Load data with progress indicator
            if i % 10 == 1 or i == total_files:
                logger.info(f"  [{i}/{total_files}] Loading {symbol}...")
            
            # Load data efficiently - the parquet files already contain symbol column
            inserted = conn.execute(f"""
                INSERT INTO ohlcv 
                SELECT * 
                FROM read_parquet('{parquet_file}')
                WHERE timestamp IS NOT NULL
            """).rowcount
            
            # Basic data quality check
            if inserted > 0:
                # Remove obviously bad data
                deleted = conn.execute(f"""
                    DELETE FROM ohlcv 
                    WHERE symbol = '{symbol}' 
                    AND (close <= 0 OR open <= 0 OR high <= 0 OR low <= 0 OR volume < 0)
                """).rowcount
                
                logger.info(f"  [{i}/{total_files}] ✓ Loaded {inserted:,} records for {symbol} (removed {deleted} bad records)")
                successful_loads += 1
            else:
                logger.warning(f"  [{i}/{total_files}] ⚠️  No records loaded for {symbol}")
                failed_loads += 1
                
        except Exception as e:
            logger.error(f"  [{i}/{total_files}] ✗ Failed to load {parquet_file.name}: {e}")
            failed_loads += 1
    
    # Create indexes for performance
    logger.info("Creating database indexes...")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_timestamp_symbol ON ohlcv (timestamp, symbol)")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_symbol ON ohlcv (symbol)")
    
    # Commit and close
    conn.commit()
    conn.close()
    
    # Report results
    end_time = time.time()
    duration = end_time - start_time
    
    logger.info("=== LOADING COMPLETE ===")
    logger.info(f"Duration: {duration:.1f} seconds")
    logger.info(f"Files processed: {total_files}")
    logger.info(f"Successful: {successful_loads}")
    logger.info(f"Failed: {failed_loads}")
    logger.info(f"Success rate: {(successful_loads/total_files*100):.1f}%")
    
    # Verify final count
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
@click.option('--dir', default='../data', help='Directory containing minute Parquet files.')
@click.option('--symbols', multiple=True, help='Specific symbols to load (e.g., --symbols AXISBANK HDFCBANK). If none, loads all.')
@click.option('--db-path', default=DUCKDB_DB_PATH, help='Path to DuckDB database.')
def load(dir: str, symbols: tuple, db_path: str):
    """Load minute Parquet files from data directory to DuckDB database."""
    data_dir = Path(dir)
    if not data_dir.exists():
        logger.error(f"Data directory {dir} does not exist.")
        return 1
    
    try:
        successful, failed = load_all_symbols_to_duckdb(
            db_path=db_path,
            data_dir=data_dir,
            symbols=list(symbols) if symbols else None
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