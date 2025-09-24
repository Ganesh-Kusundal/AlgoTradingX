#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unified Database Manager

Single interface for all database operations across scanners and trading system.
Provides centralized connection management following Clean Architecture principles.
"""

from typing import List, Dict, Any, Optional, Union
import pandas as pd
from datetime import date
import logging
from threading import Lock
from contextlib import contextmanager

from ..adapters.data.hive_market_data_adapter import HiveMarketDataAdapter
from ..domain.value_objects.market_data.symbol import Symbol
from ..domain.value_objects.trading.date_range import DateRange

logger = logging.getLogger(__name__)


class DatabaseManager:
    """
    Unified database manager for the entire trading system.
    
    This class provides a single point of access for all database operations,
    ensuring consistency across scanners, strategies, and trading components.
    
    Features:
    - Singleton pattern for application-wide consistency
    - Thread-safe operations
    - Centralized connection management
    - Clean interface for all components
    """
    
    _instance = None
    _lock = Lock()
    
    def __new__(cls, *args, **kwargs):
        """Ensure singleton pattern for application-wide consistency."""
        with cls._lock:
            if cls._instance is None:
                cls._instance = super().__new__(cls)
                cls._instance._initialized = False
            return cls._instance
    
    def __init__(self, hive_data_dir: str = "/Users/apple/Downloads/data_hive_5min"):
        """
        Initialize database manager (only called once due to singleton).
        
        Args:
            hive_data_dir: Path to Hive-partitioned data directory
        """
        if self._initialized:
            return
            
        self.hive_data_dir = hive_data_dir
        self._adapter = None
        self._initialized = True
        
        logger.info(f"DatabaseManager initialized with Hive data: {hive_data_dir}")
        # Enforce 2025-only default policy at manager level
        try:
            # Adapter will be created lazily; configure on first access
            pass
        except Exception:
            pass
    
    @property
    def adapter(self) -> HiveMarketDataAdapter:
        """Get or create the market data adapter."""
        if self._adapter is None:
            self._adapter = HiveMarketDataAdapter(hive_data_dir=self.hive_data_dir)
            # Default: restrict to 2025 only
            self._adapter.set_allowed_years([2025])
            logger.info("Created HiveMarketDataAdapter instance")
        return self._adapter

    def set_allowed_years(self, years: Optional[List[int]]) -> None:
        """Configure which years are allowed to be loaded by the adapter.
        Pass None to allow all years. Default policy is [2025].
        """
        self.adapter.set_allowed_years(years)
    
    @contextmanager
    def get_connection(self):
        """
        Get database connection with proper resource management.
        
        Yields:
            HiveMarketDataAdapter instance
        """
        try:
            yield self.adapter
        except Exception as e:
            logger.error(f"Database operation failed: {e}")
            raise
    
    # ========== SCANNER INTERFACE ==========
    
    def get_scanner_data(self, 
                        symbol: Union[str, Symbol], 
                        lookback_days: int = 30,
                        end_date: Optional[str] = None) -> pd.DataFrame:
        """
        Get data optimized for scanner operations.
        
        Args:
            symbol: Stock symbol
            lookback_days: Number of days to look back
            end_date: End date (defaults to latest available)
            
        Returns:
            DataFrame with OHLCV data suitable for scanning
        """
        symbol_str = symbol.value if isinstance(symbol, Symbol) else symbol
        
        if not end_date:
            # Get latest available date
            dates = self.adapter.get_available_dates()
            if not dates:
                return pd.DataFrame()
            end_date = dates[-1]
        
        # Calculate start date
        from datetime import datetime, timedelta
        end_dt = datetime.strptime(end_date, '%Y-%m-%d')
        start_dt = end_dt - timedelta(days=lookback_days)
        start_date = start_dt.strftime('%Y-%m-%d')
        
        return self.adapter.get_symbol_data(symbol_str, start_date, end_date)
    
    def get_market_scan_data(self, 
                            symbols: Optional[List[Union[str, Symbol]]] = None,
                            lookback_days: int = 5) -> pd.DataFrame:
        """
        Get recent data for multiple symbols (optimized for market-wide scans).
        
        Args:
            symbols: Optional list of symbols (None = all symbols)
            lookback_days: Days to look back
            
        Returns:
            DataFrame with recent data for specified symbols
        """
        if symbols is None:
            symbols = self.adapter.get_available_symbols()
        
        symbol_strs = [s.value if isinstance(s, Symbol) else s for s in symbols]
        
        # Get recent date range
        dates = self.adapter.get_available_dates()
        if not dates or len(dates) < lookback_days:
            return pd.DataFrame()
        
        start_date = dates[-lookback_days]
        end_date = dates[-1]
        
        return self.adapter.get_symbols_data(symbol_strs, start_date, end_date)
    
    def get_symbols_for_scanning(self, 
                               min_volume: Optional[int] = None,
                               sector_filter: Optional[str] = None) -> List[str]:
        """
        Get list of symbols suitable for scanning with optional filters.
        
        Args:
            min_volume: Minimum average volume filter
            sector_filter: Sector filter (not implemented yet)
            
        Returns:
            List of symbol strings suitable for scanning
        """
        symbols = self.adapter.get_available_symbols()
        
        # TODO: Add volume and sector filtering when metadata is available
        if min_volume or sector_filter:
            logger.warning("Volume and sector filtering not yet implemented")
        
        return symbols
    
    # ========== TRADING SYSTEM INTERFACE ==========
    
    def get_symbol_data(self, 
                       symbol: Union[str, Symbol],
                       start_date: Optional[str] = None,
                       end_date: Optional[str] = None,
                       limit: Optional[int] = None) -> pd.DataFrame:
        """
        Get OHLCV data for a specific symbol.
        
        Args:
            symbol: Stock symbol
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            limit: Maximum number of records
            
        Returns:
            DataFrame with OHLCV data
        """
        symbol_str = symbol.value if isinstance(symbol, Symbol) else symbol
        return self.adapter.get_symbol_data(symbol_str, start_date, end_date, limit)
    
    def get_latest_data(self, 
                       symbol: Union[str, Symbol], 
                       limit: int = 100) -> pd.DataFrame:
        """
        Get the most recent data for a symbol.
        
        Args:
            symbol: Stock symbol
            limit: Number of recent records
            
        Returns:
            DataFrame with latest OHLCV data
        """
        symbol_str = symbol.value if isinstance(symbol, Symbol) else symbol
        return self.adapter.get_latest_data(symbol_str, limit)
    
    def get_symbols_data(self, 
                        symbols: List[Union[str, Symbol]],
                        start_date: Optional[str] = None,
                        end_date: Optional[str] = None) -> pd.DataFrame:
        """
        Get OHLCV data for multiple symbols.
        
        Args:
            symbols: List of stock symbols
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            
        Returns:
            DataFrame with OHLCV data for all symbols
        """
        symbol_strs = [s.value if isinstance(s, Symbol) else s for s in symbols]
        return self.adapter.get_symbols_data(symbol_strs, start_date, end_date)
    
    def get_date_data(self, 
                     target_date: str,
                     symbols: Optional[List[Union[str, Symbol]]] = None) -> pd.DataFrame:
        """
        Get OHLCV data for all symbols on a specific date.
        
        Args:
            target_date: Target date (YYYY-MM-DD)
            symbols: Optional list of symbols to filter
            
        Returns:
            DataFrame with OHLCV data for the date
        """
        symbol_strs = None
        if symbols:
            symbol_strs = [s.value if isinstance(s, Symbol) else s for s in symbols]
        
        return self.adapter.get_date_data(target_date, symbol_strs)
    
    # ========== METADATA INTERFACE ==========
    
    def get_available_symbols(self) -> List[str]:
        """Get list of all available symbols."""
        return self.adapter.get_available_symbols()
    
    def get_available_dates(self) -> List[str]:
        """Get list of all available trading dates."""
        return self.adapter.get_available_dates()
    
    def get_symbol_info(self, symbol: Union[str, Symbol]) -> Dict[str, Any]:
        """
        Get information about a symbol.
        
        Args:
            symbol: Symbol to get info for
            
        Returns:
            Dictionary with symbol information
        """
        symbol_obj = Symbol(symbol) if isinstance(symbol, str) else symbol
        return self.adapter.get_symbol_info(symbol_obj)
    
    def get_date_range(self) -> Dict[str, str]:
        """
        Get the available date range.
        
        Returns:
            Dictionary with start and end dates
        """
        dates = self.get_available_dates()
        if not dates:
            return {'start': None, 'end': None}
        return {'start': dates[0], 'end': dates[-1]}
    
    # ========== ANALYTICS INTERFACE ==========
    
    def execute_custom_query(self, query: str) -> pd.DataFrame:
        """
        Execute custom SQL query on market data.
        
        Args:
            query: SQL query string
            
        Returns:
            DataFrame with query results
        """
        return self.adapter.execute_custom_query(query)
    
    def get_market_summary(self, 
                          date_filter: Optional[str] = None,
                          year: Optional[int] = None) -> pd.DataFrame:
        """
        Get market summary statistics.
        
        Args:
            date_filter: Optional date filter
            year: Optional year filter
            
        Returns:
            DataFrame with summary statistics
        """
        # If no explicit year is requested, enforce 2025
        effective_year = year if year is not None else 2025
        return self.adapter.get_market_summary(date_filter, effective_year)
    
    def create_daily_ohlcv(self, 
                          symbols: Optional[List[str]] = None,
                          start_date: Optional[str] = None,
                          end_date: Optional[str] = None) -> pd.DataFrame:
        """
        Aggregate 5-minute data to daily OHLCV bars.
        
        Args:
            symbols: Optional list of symbols
            start_date: Start date filter
            end_date: End date filter
            
        Returns:
            DataFrame with daily OHLCV data
        """
        return self.adapter.create_daily_ohlcv(symbols, start_date, end_date)
    
    # ========== SYSTEM MANAGEMENT ==========
    
    def health_check(self) -> Dict[str, Any]:
        """
        Perform comprehensive health check.
        
        Returns:
            Dictionary with health status and metrics
        """
        try:
            adapter_health = self.adapter.health_check()
            
            return {
                'database_manager': {
                    'status': 'healthy',
                    'initialized': self._initialized,
                    'hive_data_dir': self.hive_data_dir
                },
                'adapter': adapter_health,
                'overall_status': adapter_health.get('status', 'unknown')
            }
            
        except Exception as e:
            logger.error(f"Health check failed: {e}")
            return {
                'database_manager': {
                    'status': 'unhealthy',
                    'error': str(e)
                },
                'overall_status': 'unhealthy'
            }
    
    def get_performance_stats(self) -> Dict[str, Any]:
        """
        Get performance statistics.
        
        Returns:
            Dictionary with performance metrics
        """
        symbols = self.get_available_symbols()
        dates = self.get_available_dates()
        
        return {
            'symbols_count': len(symbols),
            'dates_count': len(dates),
            'date_range': self.get_date_range(),
            'data_coverage': f"{len(symbols)} symbols × {len(dates)} dates",
            'estimated_partitions': len(symbols) * len(dates)
        }
    
    def cleanup(self):
        """Clean up database connections and resources."""
        if self._adapter:
            try:
                # Close any open connections
                if hasattr(self._adapter, '_connection') and self._adapter._connection:
                    self._adapter._connection.close()
            except Exception as e:
                logger.warning(f"Error during cleanup: {e}")
            finally:
                self._adapter = None
        
        logger.info("DatabaseManager cleanup completed")
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.cleanup()


# ========== GLOBAL ACCESS FUNCTIONS ==========

# Global instance
_database_manager = None

def get_database_manager(hive_data_dir: str = "/Users/apple/Downloads/data_hive_5min") -> DatabaseManager:
    """
    Get the global database manager instance.
    
    Args:
        hive_data_dir: Path to Hive data directory (only used on first call)
        
    Returns:
        DatabaseManager singleton instance
    """
    global _database_manager
    if _database_manager is None:
        _database_manager = DatabaseManager(hive_data_dir=hive_data_dir)
    return _database_manager

def initialize_database(hive_data_dir: str = "/Users/apple/Downloads/data_hive_5min"):
    """
    Initialize the global database manager.
    
    Args:
        hive_data_dir: Path to Hive data directory
    """
    global _database_manager
    _database_manager = DatabaseManager(hive_data_dir=hive_data_dir)
    logger.info("Global database manager initialized")

def cleanup_database():
    """Cleanup the global database manager."""
    global _database_manager
    if _database_manager:
        _database_manager.cleanup()
        _database_manager = None
        logger.info("Global database manager cleaned up")

# ========== CONVENIENCE FUNCTIONS FOR SCANNERS ==========

def get_scanner_symbols(min_volume: Optional[int] = None) -> List[str]:
    """Get symbols suitable for scanning."""
    db = get_database_manager()
    return db.get_symbols_for_scanning(min_volume=min_volume)

def get_scanner_data(symbol: str, lookback_days: int = 30) -> pd.DataFrame:
    """Get data for scanner operations."""
    db = get_database_manager()
    return db.get_scanner_data(symbol, lookback_days)

def get_market_scan_data(symbols: Optional[List[str]] = None, lookback_days: int = 5) -> pd.DataFrame:
    """Get market-wide scan data."""
    db = get_database_manager()
    return db.get_market_scan_data(symbols, lookback_days)

# ========== CONVENIENCE FUNCTIONS FOR TRADING ==========

def get_symbol_data(symbol: str, start_date: str = None, end_date: str = None, limit: int = None) -> pd.DataFrame:
    """Get symbol data for trading operations."""
    db = get_database_manager()
    return db.get_symbol_data(symbol, start_date, end_date, limit)

def get_latest_data(symbol: str, limit: int = 100) -> pd.DataFrame:
    """Get latest data for a symbol."""
    db = get_database_manager()
    return db.get_latest_data(symbol, limit)

def get_available_symbols() -> List[str]:
    """Get all available symbols."""
    db = get_database_manager()
    return db.get_available_symbols()

def get_available_dates() -> List[str]:
    """Get all available dates."""
    db = get_database_manager()
    return db.get_available_dates()


# Example usage and testing
if __name__ == "__main__":
    # Example of how to use the unified database manager
    with get_database_manager() as db:
        # Health check
        health = db.health_check()
        print(f"Database health: {health['overall_status']}")
        
        # Get performance stats
        stats = db.get_performance_stats()
        print(f"Data coverage: {stats['data_coverage']}")
        
        # Scanner usage example
        symbols = db.get_symbols_for_scanning()
        if symbols:
            scan_data = db.get_scanner_data(symbols[0], lookback_days=10)
            print(f"Scanner data for {symbols[0]}: {scan_data.shape}")
        
        # Trading usage example
        if symbols:
            latest = db.get_latest_data(symbols[0], limit=5)
            print(f"Latest data for {symbols[0]}: {latest.shape}")


