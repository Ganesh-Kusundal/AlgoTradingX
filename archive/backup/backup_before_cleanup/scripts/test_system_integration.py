#!/usr/bin/python
# -*- coding: utf-8 -*-
# test_system_integration.py - Test overall system integration

import sys
import os
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

import logging
import duckdb

# Local imports after path is set
from src.infrastructure.database_manager import initialize_database, # # mount_data no longer needed - data pre-mounted no longer needed - data pre-mounted, get_database_manager().execute_custom_query
from src.scanners.volume_spike_scanner import detect_volume_spikes
from src.scanners.support_resistance_scanner import detect_support_resistance
from src.dashboard import run_dashboard

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_data_access():
    """Test data access methods."""
    logger.info("Testing data access methods...")
    
    try:
        # Test direct parquet access
        initialize_database()
        # # mount_data no longer needed - data pre-mounted no longer needed - data pre-mounted()
        df = get_database_manager().execute_custom_query('SELECT COUNT(*) as count FROM "AXISBANK"')
        parquet_count = df.iloc[0]["count"]
        logger.info(f"✓ Direct parquet access: {parquet_count:,} records")
        
        return True
    except Exception as e:
        logger.error(f"✗ Data access test failed: {e}")
        return False

def test_scanners():
    """Test scanner functionality."""
    logger.info("Testing scanner functionality...")
    
    try:
        # Test volume spike scanner
        spikes = detect_volume_spikes('AXISBANK', 2.0, 20)
        logger.info(f"✓ Volume spike scanner: {len(spikes)} spikes detected")
        
        # Test support/resistance scanner
        levels = detect_support_resistance('AXISBANK', '2023-01-03', 20, 5)
        support_count = len(levels["support_levels"])
        resistance_count = len(levels["resistance_levels"])
        logger.info(f"✓ Support/Resistance scanner: {support_count} support, {resistance_count} resistance levels")
        
        return True
    except Exception as e:
        logger.error(f"✗ Scanner test failed: {e}")
        return False

def test_database_features():
    """Test database features with our improved loader."""
    logger.info("Testing database features...")
    
    try:
        # Test database connection with existing database
        conn = duckdb.connect('data/duckdb/fifty_test.db')
        
        # Test basic query
        result = conn.execute("SELECT COUNT(*) FROM ohlcv WHERE symbol = 'JUSTDIAL'").fetchone()
        db_count = result[0]
        logger.info(f"✓ Database access: {db_count:,} records for JUSTDIAL")
        
        # Test analytical views
        result = conn.execute("SELECT COUNT(*) FROM daily_ohlcv WHERE symbol = 'JUSTDIAL'").fetchone()
        daily_count = result[0]
        logger.info(f"✓ Daily view: {daily_count:,} daily records for JUSTDIAL")
        
        # Test data quality
        result = conn.execute("""
            SELECT 
                COUNT(DISTINCT symbol) as symbols,
                COUNT(*) as total_records,
                MIN(timestamp) as start_date,
                MAX(timestamp) as end_date
            FROM ohlcv
        """).fetchone()
        logger.info(f"✓ Database summary: {result[0]} symbols, {result[1]:,} records")
        logger.info(f"  Date range: {result[2]} to {result[3]}")
        
        conn.close()
        return True
    except Exception as e:
        logger.error(f"✗ Database features test failed: {e}")
        return False

def test_dashboard():
    """Test dashboard functionality."""
    logger.info("Testing dashboard functionality...")
    
    try:
        result = run_dashboard()
        logger.info(f"✓ Dashboard setup: {'Ready' if result else 'Failed'}")
        return result
    except Exception as e:
        logger.error(f"✗ Dashboard test failed: {e}")
        return False

def test_core_components():
    """Test core system components."""
    logger.info("Testing core components...")
    
    try:
        # Test strategy imports
        from src.strategies.simple_ma import SimpleMAStrategy
        from src.core.backtest import Backtest
        logger.info("✓ Core components imported successfully")
        
        # Test backtesting engine import
        from src.backtesting.engine import BacktestEngine
        logger.info("✓ Backtesting engine imported successfully")
        
        return True
    except Exception as e:
        logger.error(f"✗ Core components test failed: {e}")
        return False

def main():
    """Run all integration tests."""
    logger.info("=== SYSTEM INTEGRATION TEST ===")
    
    tests = [
        ("Data Access", test_data_access),
        ("Scanners", test_scanners),
        ("Database Features", test_database_features),
        ("Dashboard", test_dashboard),
        ("Core Components", test_core_components)
    ]
    
    passed = 0
    failed = 0
    
    for test_name, test_func in tests:
        try:
            if test_func():
                logger.info(f"✓ {test_name} test PASSED")
                passed += 1
            else:
                logger.error(f"✗ {test_name} test FAILED")
                failed += 1
        except Exception as e:
            logger.error(f"✗ {test_name} test FAILED with exception: {e}")
            failed += 1
        logger.info("")  # Blank line for readability
    
    logger.info("=== TEST RESULTS ===")
    logger.info(f"Passed: {passed}")
    logger.info(f"Failed: {failed}")
    logger.info(f"Total: {passed + failed}")
    
    if failed == 0:
        logger.info("🎉 ALL TESTS PASSED - System is fully integrated and working!")
        return 0
    else:
        logger.error(f"❌ {failed} tests failed - System integration issues detected")
        return 1

if __name__ == '__main__':
    exit(main())