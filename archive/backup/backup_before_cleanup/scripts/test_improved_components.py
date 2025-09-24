#!/usr/bin/python
# -*- coding: utf-8 -*-
# test_improved_components.py - Test script for improved components

import sys
import os
import logging
from pathlib import Path

# Add src to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_database_manager():
    """Test DatabaseManager functionality."""
    logger.info("Testing DatabaseManager...")
    
    # Import after path is set
    from database.database_manager import DatabaseManager
    
    # Test initialization
    db_manager = DatabaseManager('data/duckdb/test_component.db')
    
    try:
        # Test connection
        db_manager.connect()
        logger.info("✓ Database connection successful")
        
        # Test schema initialization
        db_manager.initialize_schema()
        logger.info("✓ Schema initialization successful")
        
        # Test analytical views
        db_manager.create_analytical_views()
        logger.info("✓ Analytical views creation successful")
        
        # Test quality report
        report = db_manager.get_data_quality_report()
        logger.info(f"✓ Quality report generated: {report}")
        
    except Exception as e:
        logger.error(f"DatabaseManager test failed: {e}")
        return False
    finally:
        db_manager.close()
    
    logger.info("DatabaseManager tests passed!")
    return True

def test_data_loader():
    """Test improved data loader with a single symbol."""
    logger.info("Testing improved data loader...")
    
    # Import after path is set
    from improved_data_loader import load_all_data
    
    try:
        # Test with single symbol
        loaded, failed = load_all_data(
            db_path='data/duckdb/test_loader.db',
            data_dir='data',
            symbols=['AXISBANK']
        )
        
        logger.info(f"✓ Data loader test successful: {loaded} rows loaded, {failed} failed")
        return True
        
    except Exception as e:
        logger.error(f"Data loader test failed: {e}")
        return False

def main():
    """Run all tests."""
    logger.info("Running component tests...")
    
    tests = [
        test_database_manager,
        test_data_loader
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            if test():
                passed += 1
            else:
                failed += 1
        except Exception as e:
            logger.error(f"Test {test.__name__} failed with exception: {e}")
            failed += 1
    
    logger.info(f"Test results: {passed} passed, {failed} failed")
    
    if failed > 0:
        return 1
    return 0

if __name__ == '__main__':
    exit(main())