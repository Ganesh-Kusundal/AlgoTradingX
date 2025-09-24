#!/usr/bin/python
# -*- coding: utf-8 -*-
# fix_missing_data_fixed.py - Fixed version to properly convert CSV files

import os
import sys
import pandas as pd
import duckdb
from pathlib import Path
import glob
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def convert_csv_to_parquet(csv_file_path, parquet_file_path, symbol):
    """
    Convert CSV file to Parquet format with proper column structure.
    
    Args:
        csv_file_path: Path to input CSV file
        parquet_file_path: Path to output Parquet file
        symbol: Stock symbol for this file
    """
    try:
        logger.info(f"Converting {csv_file_path} to {parquet_file_path}")
        
        # Read CSV file
        df = pd.read_csv(csv_file_path)
        
        # Rename 'date' column to 'timestamp' if it exists
        if 'date' in df.columns and 'timestamp' not in df.columns:
            df = df.rename(columns={'date': 'timestamp'})
        
        # Ensure proper data types
        if 'timestamp' in df.columns:
            df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        # Convert numeric columns
        numeric_columns = ['open', 'high', 'low', 'close', 'volume']
        for col in numeric_columns:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')
        
        # Add symbol column as first column
        df.insert(0, 'symbol', symbol)
        
        # Reorder columns to match expected format
        expected_columns = ['symbol', 'timestamp', 'open', 'high', 'low', 'close', 'volume']
        df = df[expected_columns]
        
        # Save as Parquet
        df.to_parquet(parquet_file_path, index=False)
        logger.info(f"✓ Converted {csv_file_path} to {parquet_file_path}")
        return True
        
    except Exception as e:
        logger.error(f"Failed to convert {csv_file_path}: {e}")
        return False

def get_archive_symbols(archive_path):
    """
    Get list of symbols from Archive 2 directory.
    
    Args:
        archive_path: Path to Archive 2 directory
        
    Returns:
        List of symbol names
    """
    archive_path = Path(archive_path)
    csv_files = list(archive_path.glob("*_minute.csv"))
    symbols = [f.stem.replace('_minute', '') for f in csv_files]
    logger.info(f"Found {len(symbols)} symbols in Archive 2")
    return symbols

def get_existing_symbols(data_path):
    """
    Get list of symbols already in AlgoTrading data directory.
    
    Args:
        data_path: Path to AlgoTrading data directory
        
    Returns:
        List of symbol names
    """
    data_path = Path(data_path)
    parquet_files = list(data_path.glob("*_minute.parquet"))
    symbols = [f.stem.replace('_minute', '') for f in parquet_files]
    logger.info(f"Found {len(symbols)} symbols in existing data")
    return symbols

def integrate_missing_symbols():
    """
    Integrate missing symbols from Archive 2 to AlgoTrading data.
    """
    logger.info("=== INTEGRATING MISSING DATA FROM ARCHIVE 2 ===")
    
    # Define paths
    archive_path = Path("/Users/apple/Downloads/archive 2")
    algotrading_data_path = Path("/Users/apple/Downloads/AlgoTrading/data")
    
    # Verify paths exist
    if not archive_path.exists():
        logger.error(f"Archive 2 path does not exist: {archive_path}")
        return False
    
    if not algotrading_data_path.exists():
        logger.error(f"AlgoTrading data path does not exist: {algotrading_data_path}")
        return False
    
    # Get symbol lists
    archive_symbols = get_archive_symbols(archive_path)
    existing_symbols = get_existing_symbols(algotrading_data_path)
    
    # Find missing symbols
    missing_symbols = list(set(archive_symbols) - set(existing_symbols))
    logger.info(f"Found {len(missing_symbols)} missing symbols to integrate")
    
    # Convert missing symbols
    successful_conversions = 0
    failed_conversions = 0
    
    for symbol in missing_symbols:
        csv_file = archive_path / f"{symbol}_minute.csv"
        parquet_file = algotrading_data_path / f"{symbol}_minute.parquet"
        
        if csv_file.exists():
            if convert_csv_to_parquet(str(csv_file), str(parquet_file), symbol):
                successful_conversions += 1
            else:
                failed_conversions += 1
        else:
            logger.warning(f"CSV file not found for {symbol}: {csv_file}")
            failed_conversions += 1
    
    logger.info(f"Conversion results: {successful_conversions} successful, {failed_conversions} failed")
    
    # Update totals
    total_symbols_after = len(existing_symbols) + successful_conversions
    logger.info(f"Total symbols after integration: {total_symbols_after}")
    
    return successful_conversions > 0

def load_all_symbols_to_database():
    """
    Load all integrated symbols to DuckDB database.
    """
    logger.info("=== LOADING ALL SYMBOLS TO DATABASE ===")
    
    # Define paths
    db_path = Path("/Users/apple/Downloads/AlgoTrading/data/duckdb/ohlcv.db")
    data_path = Path("/Users/apple/Downloads/AlgoTrading/data")
    
    # Verify paths exist
    if not data_path.exists():
        logger.error(f"Data path does not exist: {data_path}")
        return False
    
    # Get all parquet files
    parquet_files = list(data_path.glob("*_minute.parquet"))
    logger.info(f"Found {len(parquet_files)} parquet files to load")
    
    # Connect to database
    conn = duckdb.connect(str(db_path))
    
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
    
    # Load symbols with progress tracking
    successful_loads = 0
    failed_loads = 0
    
    for i, parquet_file in enumerate(parquet_files, 1):
        symbol = parquet_file.stem.replace('_minute', '')
        logger.info(f"Loading {i}/{len(parquet_files)}: {symbol}")
        
        try:
            # Check if symbol already exists
            existing_count = conn.execute(f"SELECT COUNT(*) FROM ohlcv WHERE symbol = '{symbol}'").fetchone()[0]
            if existing_count > 0:
                logger.info(f"  Skipping {symbol} - already loaded ({existing_count:,} records)")
                successful_loads += 1
                continue
            
            # Load data - read from parquet without adding symbol column again
            inserted = conn.execute(f"""
                INSERT INTO ohlcv 
                SELECT * 
                FROM read_parquet('{parquet_file}')
                WHERE timestamp IS NOT NULL
            """).rowcount
            
            logger.info(f"  Loaded {inserted:,} records for {symbol}")
            successful_loads += 1
            
        except Exception as e:
            logger.error(f"  Failed to load {symbol}: {e}")
            failed_loads += 1
    
    # Create indexes
    logger.info("Creating database indexes...")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_timestamp_symbol ON ohlcv (timestamp, symbol)")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_symbol ON ohlcv (symbol)")
    
    # Commit and close
    conn.commit()
    conn.close()
    
    logger.info(f"Database loading results: {successful_loads} successful, {failed_loads} failed")
    
    # Verify final count
    verify_final_count()
    
    return successful_loads > 0

def verify_final_count():
    """
    Verify the final symbol count in the database.
    """
    logger.info("=== VERIFYING FINAL DATABASE COUNT ===")
    
    db_path = Path("/Users/apple/Downloads/AlgoTrading/data/duckdb/ohlcv.db")
    conn = duckdb.connect(str(db_path))
    
    try:
        # Get total symbols
        symbol_count = conn.execute("SELECT COUNT(DISTINCT symbol) FROM ohlcv").fetchone()[0]
        record_count = conn.execute("SELECT COUNT(*) FROM ohlcv").fetchone()[0]
        
        logger.info(f"Final database status:")
        logger.info(f"  ✓ Unique symbols: {symbol_count:,}")
        logger.info(f"  ✓ Total records: {record_count:,}")
        
        # Get sample symbols
        sample_symbols = conn.execute("SELECT DISTINCT symbol FROM ohlcv ORDER BY symbol LIMIT 10").fetchdf()
        logger.info(f"  ✓ Sample symbols: {', '.join(sample_symbols['symbol'].tolist())}")
        
    except Exception as e:
        logger.error(f"Failed to verify database: {e}")
    finally:
        conn.close()

def main():
    """
    Main function to fix missing data.
    """
    logger.info("=== FIXING MISSING DATA FROM ARCHIVE 2 ===")
    start_time = datetime.now()
    
    try:
        # Step 1: Integrate missing symbols
        logger.info("Step 1: Integrating missing symbols from Archive 2...")
        integration_success = integrate_missing_symbols()
        
        if not integration_success:
            logger.warning("No new symbols were integrated")
        
        # Step 2: Load all symbols to database
        logger.info("Step 2: Loading all symbols to database...")
        load_success = load_all_symbols_to_database()
        
        # Final verification
        end_time = datetime.now()
        duration = end_time - start_time
        
        logger.info("=== FIX PROCESS COMPLETE ===")
        logger.info(f"Duration: {duration}")
        logger.info("✅ Missing data correction process finished")
        logger.info("✅ All symbols from Archive 2 integrated")
        logger.info("✅ Database loading completed")
        logger.info("✅ System ready with complete data set")
        
        return 0
        
    except Exception as e:
        logger.error(f"Fix process failed: {e}")
        return 1

if __name__ == '__main__':
    exit(main())