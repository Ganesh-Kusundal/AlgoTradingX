#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Hive-Based Centralized Database Manager

This module replaces the old database manager with a new implementation that
exclusively uses the Hive-partitioned 5-minute data format. It provides high-performance
access to market data with automatic partition pruning and optimized queries.
"""

from src.adapters.data.hive_market_data_adapter import HiveMarketDataAdapter
import pandas as pd
from typing import List, Dict, Any, Optional, Union
from datetime import datetime, date
import logging

logger = logging.getLogger(__name__)

# Global adapter instance
_hive_adapter = None

def get_hive_adapter() -> HiveMarketDataAdapter:
    """Get or create the global Hive market data adapter."""
    global _hive_adapter
    if _hive_adapter is None:
        _hive_adapter = HiveMarketDataAdapter()
    return _hive_adapter

def init_hive_db(hive_data_dir: str = "data_hive_5min") -> HiveMarketDataAdapter:
    """
    Initialize the Hive-based database connection.
    
    Args:
        hive_data_dir: Path to Hive-partitioned data directory
        
    Returns:
        HiveMarketDataAdapter instance
    """
    global _hive_adapter
    _hive_adapter = HiveMarketDataAdapter(hive_data_dir=hive_data_dir)
    logger.info(f"Initialized Hive database with data directory: {hive_data_dir}")
    return _hive_adapter

def get_symbol_data(symbol: str, 
                   start_date: Optional[str] = None,
                   end_date: Optional[str] = None,
                   limit: Optional[int] = None) -> pd.DataFrame:
    """
    Get OHLCV data for a specific symbol.
    
    Args:
        symbol: Stock symbol
        start_date: Start date in YYYY-MM-DD format
        end_date: End date in YYYY-MM-DD format
        limit: Maximum number of records
        
    Returns:
        DataFrame with OHLCV data
    """
    adapter = get_hive_adapter()
    return adapter.get_symbol_data(symbol, start_date, end_date, limit)

def get_symbols_data(symbols: List[str],
                    start_date: Optional[str] = None,
                    end_date: Optional[str] = None) -> pd.DataFrame:
    """
    Get OHLCV data for multiple symbols.
    
    Args:
        symbols: List of stock symbols
        start_date: Start date in YYYY-MM-DD format
        end_date: End date in YYYY-MM-DD format
        
    Returns:
        DataFrame with OHLCV data for all symbols
    """
    adapter = get_hive_adapter()
    return adapter.get_symbols_data(symbols, start_date, end_date)

def get_date_data(target_date: str,
                 symbols: Optional[List[str]] = None) -> pd.DataFrame:
    """
    Get OHLCV data for all symbols on a specific date.
    
    Args:
        target_date: Target date in YYYY-MM-DD format
        symbols: Optional list of symbols to filter
        
    Returns:
        DataFrame with OHLCV data for the date
    """
    adapter = get_hive_adapter()
    return adapter.get_date_data(target_date, symbols)

def get_latest_data(symbol: str, limit: int = 100) -> pd.DataFrame:
    """
    Get the most recent data for a symbol.
    
    Args:
        symbol: Stock symbol
        limit: Number of recent records
        
    Returns:
        DataFrame with latest OHLCV data
    """
    adapter = get_hive_adapter()
    return adapter.get_latest_data(symbol, limit)

def get_available_symbols() -> List[str]:
    """Get list of all available symbols."""
    adapter = get_hive_adapter()
    return adapter.get_available_symbols()

def get_available_dates() -> List[str]:
    """Get list of all available trading dates."""
    adapter = get_hive_adapter()
    return adapter.get_available_dates()

def execute_query(sql: str) -> pd.DataFrame:
    """
    Execute custom SQL query on market data.
    
    Args:
        sql: SQL query string
        
    Returns:
        DataFrame with query results
    """
    adapter = get_hive_adapter()
    return adapter.execute_custom_query(sql)

def get_market_summary(date_filter: Optional[str] = None) -> pd.DataFrame:
    """
    Get market summary statistics.
    
    Args:
        date_filter: Optional SQL date filter
        
    Returns:
        DataFrame with summary statistics
    """
    adapter = get_hive_adapter()
    return adapter.get_market_summary(date_filter)

def create_daily_ohlcv(symbols: Optional[List[str]] = None,
                      start_date: Optional[str] = None,
                      end_date: Optional[str] = None) -> pd.DataFrame:
    """
    Create daily OHLCV bars from 5-minute data.
    
    Args:
        symbols: Optional list of symbols
        start_date: Start date filter
        end_date: End date filter
        
    Returns:
        DataFrame with daily OHLCV data
    """
    adapter = get_hive_adapter()
    return adapter.create_daily_ohlcv(symbols, start_date, end_date)

# Legacy compatibility functions
def init_db():
    """Legacy compatibility function."""
    return init_hive_db()

def mount_data(path: str = None, subset_symbols: list = None, create_ohlcv: bool = False):
    """Legacy compatibility function - data is already mounted via Hive."""
    logger.info("Data mounting not required with Hive format - data is pre-partitioned")
    return True

def query_data(sql: str):
    """Legacy compatibility function."""
    return execute_query(sql)

# Scanner-specific helper functions
def get_scanner_data(symbol: str, 
                    lookback_days: int = 30,
                    end_date: Optional[str] = None) -> pd.DataFrame:
    """
    Get data optimized for scanner operations.
    
    Args:
        symbol: Stock symbol
        lookback_days: Number of days to look back
        end_date: End date (defaults to latest available)
        
    Returns:
        DataFrame with OHLCV data
    """
    if not end_date:
        # Get the latest available date for this symbol
        adapter = get_hive_adapter()
        latest_df = adapter.get_latest_data(symbol, limit=1)
        if len(latest_df) == 0:
            return pd.DataFrame()
        end_date = latest_df['date'].max().strftime('%Y-%m-%d')
    
    # Calculate start date
    from datetime import datetime, timedelta
    end_dt = datetime.strptime(end_date, '%Y-%m-%d')
    start_dt = end_dt - timedelta(days=lookback_days)
    start_date = start_dt.strftime('%Y-%m-%d')
    
    return get_symbol_data(symbol, start_date, end_date)

def get_all_symbols_recent_data(lookback_hours: int = 24) -> pd.DataFrame:
    """
    Get recent data for all symbols (optimized for scanners).
    
    Args:
        lookback_hours: Hours to look back
        
    Returns:
        DataFrame with recent data for all symbols
    """
    adapter = get_hive_adapter()
    
    # Get the latest available date
    dates = adapter.get_available_dates()
    if not dates:
        return pd.DataFrame()
    
    latest_date = dates[-1]
    
    # For 5-minute data, get the last few days to ensure we have enough data
    from datetime import datetime, timedelta
    end_dt = datetime.strptime(latest_date, '%Y-%m-%d')
    start_dt = end_dt - timedelta(days=2)  # Get 2 days to ensure coverage
    start_date = start_dt.strftime('%Y-%m-%d')
    
    # Get data for all symbols
    symbols = adapter.get_available_symbols()
    df = adapter.get_symbols_data(symbols, start_date, latest_date)
    
    # Filter to only recent hours if needed
    if lookback_hours < 48:
        cutoff_time = end_dt - timedelta(hours=lookback_hours)
        df = df[df['date'] >= cutoff_time]
    
    return df

__all__ = [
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
    # Legacy compatibility
    'init_db',
    'mount_data',
    'query_data'
]