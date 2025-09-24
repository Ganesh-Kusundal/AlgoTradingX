#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Infrastructure Layer

Contains infrastructure components like database managers, external service adapters,
and other technical concerns that support the application and domain layers.
"""

from .database.duckdb_data_handler import (
    DatabaseManager,
    get_database_manager,
    initialize_database,
    cleanup_database,
    # Scanner convenience functions
    get_scanner_symbols,
    get_scanner_data,
    get_market_scan_data,
    # Trading convenience functions
    get_symbol_data,
    get_latest_data,
    get_available_symbols,
    get_available_dates
)

__all__ = [
    # Core database manager
    'DatabaseManager',
    'get_database_manager',
    'initialize_database',
    'cleanup_database',
    
    # Scanner functions
    'get_scanner_symbols',
    'get_scanner_data', 
    'get_market_scan_data',
    
    # Trading functions
    'get_symbol_data',
    'get_latest_data',
    'get_available_symbols',
    'get_available_dates'
]





