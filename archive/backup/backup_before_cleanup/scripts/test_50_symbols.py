#!/usr/bin/python
# -*- coding: utf-8 -*-
# test_50_symbols.py - Test loading 50 symbols

import sys
import os
from pathlib import Path

# Add src to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

import logging
import time
from improved_data_loader import load_all_data

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_50_symbols():
    """Test loading 50 symbols."""
    logger.info("Testing load of 50 symbols...")
    
    # Get first 50 symbols from data directory
    data_dir = Path('../data')
    parquet_files = list(data_dir.glob("*_minute.parquet"))[:50]
    symbols = [f.stem.replace('_minute', '') for f in parquet_files]
    
    logger.info(f"Loading 50 symbols, first 5: {symbols[:5]}...")
    
    start_time = time.time()
    
    try:
        loaded, failed = load_all_data(
            db_path='../data/duckdb/fifty_test.db',
            data_dir='../data',
            symbols=symbols
        )
        
        end_time = time.time()
        duration = end_time - start_time
        
        logger.info(f"50 symbol load completed in {duration:.2f} seconds")
        logger.info(f"  Rows loaded: {loaded}")
        logger.info(f"  Symbols processed: {len(symbols) - failed}")
        logger.info(f"  Failed files: {failed}")
        logger.info(f"  Average rows per symbol: {loaded // len(symbols) if len(symbols) > 0 else 0}")
        
        return loaded, failed, duration
        
    except Exception as e:
        logger.error(f"50 symbol load failed: {e}")
        raise

def main():
    """Run 50 symbol test."""
    logger.info("Running 50 symbol load test...")
    
    try:
        loaded, failed, duration = test_50_symbols()
        logger.info(f"✓ 50 symbol test passed: {loaded} rows, {failed} failed in {duration:.2f} seconds")
        
        # Verify database contents
        import duckdb
        conn = duckdb.connect('../data/duckdb/fifty_test.db')
        total_records = conn.execute('SELECT COUNT(*) FROM ohlcv').fetchone()[0]
        unique_symbols = conn.execute('SELECT COUNT(DISTINCT symbol) FROM ohlcv').fetchone()[0]
        logger.info(f"Database verification: {total_records} records, {unique_symbols} symbols")
        conn.close()
        
        return 0
        
    except Exception as e:
        logger.error(f"✗ 50 symbol test failed: {e}")
        return 1

if __name__ == '__main__':
    exit(main())