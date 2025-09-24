#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Database Module

Provides centralized database access using the new Hive-partitioned data format.
All database operations should use the new infrastructure for consistency and performance.
"""

# New Hive-based database infrastructure
from .hive_db_manager import (
    init_hive_db,
    get_hive_adapter,
    get_symbol_data,
    get_symbols_data,
    get_date_data,
    get_latest_data,
    get_available_symbols,
    get_available_dates,
    execute_query,
    get_market_summary,
    create_daily_ohlcv,
    get_scanner_data,
    get_all_symbols_recent_data
)

# Application-level database manager
from ..core.database_manager import (
    initialize_database,
    get_database_manager,
    cleanup_database
)

# Legacy compatibility (deprecated - use new infrastructure)
from .hive_db_manager import (
    init_db,  # Legacy wrapper
    mount_data,  # Legacy wrapper  
    query_data  # Legacy wrapper
)

# Main exports for the new infrastructure
__all__ = [
    # Primary Hive database functions
    'init_hive_db',
    'get_hive_adapter',
    'get_symbol_data',
    'get_symbols_data', 
    'get_date_data',
    'get_latest_data',
    'get_available_symbols',
    'get_available_dates',
    'execute_query',
    'get_market_summary',
    'create_daily_ohlcv',
    'get_scanner_data',
    'get_all_symbols_recent_data',
    
    # Application-level management
    'initialize_database',
    'get_database_manager',
    'cleanup_database',
    
    # Legacy compatibility (deprecated)
    'init_db',
    'mount_data',
    'query_data'
]

# Migration notice
import warnings
import logging

logger = logging.getLogger(__name__)

def _migration_warning(old_function: str, new_function: str):
    """Show migration warning for deprecated functions."""
    warnings.warn(
        f"{old_function} is deprecated. Use {new_function} instead. "
        f"See documentation for migration guide.",
        DeprecationWarning,
        stacklevel=3
    )
    logger.warning(f"Using deprecated function {old_function}. Migrate to {new_function}")

# Override legacy imports with migration warnings
_original_init_db = init_db
_original_mount_data = mount_data
_original_query_data = query_data

def init_db():
    """Legacy function - use initialize_database() instead."""
    _migration_warning("init_db", "initialize_database")
    return _original_init_db()

def mount_data(path=None, subset_symbols=None, create_ohlcv=False):
    """Legacy function - data is already mounted in Hive format."""
    _migration_warning("mount_data", "initialize_database")
    return _original_mount_data(path, subset_symbols, create_ohlcv)

def query_data(sql):
    """Legacy function - use execute_query() instead.""" 
    _migration_warning("query_data", "execute_query")
    return _original_query_data(sql)

# Update module-level variables for the new system
__version__ = "2.0.0"
__status__ = "Production"
__description__ = "Hive-partitioned market data access with modern infrastructure"