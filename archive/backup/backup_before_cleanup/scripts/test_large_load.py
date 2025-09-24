#!/usr/bin/python
# -*- coding: utf-8 -*-
# test_large_load.py - Test loading multiple symbols

import sys
import os
from pathlib import Path

# Add src to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

import logging
from improved_data_loader import load_all_data

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_sample_load():
    """Test loading a sample of symbols."""
    logger.info("Testing sample load of 10 symbols...")
    
    # Get first 10 symbols from data directory
    data_dir = Path('../data')
    parquet_files = list(data_dir.glob("*_minute.parquet"))[:10]
    symbols = [f.stem.replace('_minute', '') for f in parquet_files]
    
    logger.info(f"Loading symbols: {symbols[:5]}...")  # Show first 5
    
    try:
        loaded, failed = load_all_data(
            db_path='../data/duckdb/sample_test.db',
            data_dir='../data',
            symbols=symbols
        )
        
        logger.info(f"Sample load completed: {loaded} rows loaded, {failed} failed")
        return loaded, failed
        
    except Exception as e:
        logger.error(f"Sample load failed: {e}")
        raise

def test_single_large_symbol():
    """Test loading a symbol with lots of data."""
    logger.info("Testing single large symbol (AXISBANK)...")
    
    try:
        loaded, failed = load_all_data(
            db_path='../data/duckdb/large_symbol_test.db',
            data_dir='../data',
            symbols=['AXISBANK']
        )
        
        logger.info(f"Large symbol load completed: {loaded} rows loaded, {failed} failed")
        return loaded, failed
        
    except Exception as e:
        logger.error(f"Large symbol load failed: {e}")
        raise

def get_symbol_list():
    """Get list of all symbols."""
    data_dir = Path('../data')
    parquet_files = list(data_dir.glob("*_minute.parquet"))
    symbols = [f.stem.replace('_minute', '') for f in parquet_files]
    return symbols

def main():
    """Run tests."""
    logger.info("Running large load tests...")
    
    # Test 1: Sample load
    try:
        loaded, failed = test_sample_load()
        logger.info(f"✓ Sample load test passed: {loaded} rows, {failed} failed")
    except Exception as e:
        logger.error(f"✗ Sample load test failed: {e}")
        return 1
    
    # Test 2: Large symbol load
    try:
        loaded, failed = test_single_large_symbol()
        logger.info(f"✓ Large symbol test passed: {loaded} rows, {failed} failed")
    except Exception as e:
        logger.error(f"✗ Large symbol test failed: {e}")
        return 1
    
    # Report total symbols available
    symbols = get_symbol_list()
    logger.info(f"Total symbols available: {len(symbols)}")
    logger.info(f"First 5 symbols: {symbols[:5]}")
    logger.info(f"Last 5 symbols: {symbols[-5:]}")
    
    logger.info("All tests completed successfully!")
    return 0

if __name__ == '__main__':
    exit(main())