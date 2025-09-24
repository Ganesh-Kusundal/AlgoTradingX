#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Trading Application Coordinator

Main application class that orchestrates all components including
database connections, scanners, and strategies with proper dependency injection.
"""

import logging
from typing import Dict, List, Any, Optional
from pathlib import Path

from src.application.services.market_data_service import MarketDataService
from src.domain.services.market_data.scanner_service import ScannerService
from src.domain.services.market_data.scanner_contract import ScanCriteria
from src.scanners.volume_spike_scanner import VolumeSpikeScanner
from src.scanners.support_resistance_scanner import SupportResistanceScanner

logger = logging.getLogger(__name__)


class TradingApplication:
    """
    Main application coordinator that manages all trading system components.
    
    This class provides a clean interface for initializing and coordinating
    the market data service, scanners, strategies, and other components.
    """
    
    def __init__(self, 
                 hive_data_dir: str = "data_hive_5min",
                 config: Optional[Dict[str, Any]] = None):
        """
        Initialize the trading application.
        
        Args:
            hive_data_dir: Path to Hive-partitioned data directory
            config: Optional configuration dictionary
        """
        self.hive_data_dir = Path(hive_data_dir)
        self.config = config or {}
        
        # Core services
        self.market_data_service = None
        self.scanner_service = None
        
        # Application state
        self._initialized = False
        self._scanners_registered = False
        
        logger.info(f"Created TradingApplication with data dir: {hive_data_dir}")
    
    def initialize(self) -> bool:
        """
        Initialize all application components.
        
        Returns:
            True if initialization successful, False otherwise
        """
        try:
            logger.info("Initializing trading application...")
            
            # Initialize market data service
            self._initialize_market_data_service()
            
            # Initialize scanner service
            self._initialize_scanner_service()
            
            # Register built-in scanners
            self._register_scanners()
            
            # Validate initialization
            if not self._validate_initialization():
                logger.error("Application initialization validation failed")
                return False
            
            self._initialized = True
            logger.info("Trading application initialized successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to initialize trading application: {e}")
            return False
    
    def _initialize_market_data_service(self):
        """Initialize the market data service."""
        cache_size_mb = self.config.get('cache_size_mb', 512)
        
        self.market_data_service = MarketDataService(
            hive_data_dir=str(self.hive_data_dir),
            cache_enabled=True,
            cache_size_mb=cache_size_mb
        )
        
        logger.info("Market data service initialized")
    
    def _initialize_scanner_service(self):
        """Initialize the scanner service."""
        max_concurrent_scans = self.config.get('max_concurrent_scans', 4)
        
        self.scanner_service = ScannerService(
            market_data_service=self.market_data_service,
            max_concurrent_scans=max_concurrent_scans
        )
        
        logger.info("Scanner service initialized")
    
    def _register_scanners(self):
        """Register all available scanners."""
        try:
            # Register volume spike scanner
            volume_scanner = VolumeSpikeScanner()
            self.scanner_service.register_scanner(volume_scanner)
            
            # Register support/resistance scanner  
            sr_scanner = SupportResistanceScanner()
            self.scanner_service.register_scanner(sr_scanner)
            
            self._scanners_registered = True
            logger.info("All scanners registered successfully")
            
        except Exception as e:
            logger.error(f"Failed to register scanners: {e}")
            raise
    
    def _validate_initialization(self) -> bool:
        """Validate that all components initialized correctly."""
        try:
            # Check market data service
            market_health = self.market_data_service.health_check()
            if market_health.get('status') != 'healthy':
                logger.error(f"Market data service unhealthy: {market_health}")
                return False
            
            # Check scanner service
            scanner_health = self.scanner_service.health_check()
            if scanner_health.get('status') not in ['healthy', 'degraded']:
                logger.error(f"Scanner service unhealthy: {scanner_health}")
                return False
            
            # Check data availability
            symbols = self.market_data_service.get_available_symbols()
            if len(symbols) == 0:
                logger.error("No symbols available in market data")
                return False
            
            logger.info(f"Validation passed: {len(symbols)} symbols available")
            return True
            
        except Exception as e:
            logger.error(f"Validation failed: {e}")
            return False
    
    def get_available_symbols(self) -> List[str]:
        """Get list of available symbols."""
        self._ensure_initialized()
        return self.market_data_service.get_available_symbols()
    
    def get_available_dates(self) -> List[str]:
        """Get list of available trading dates."""
        self._ensure_initialized()
        return self.market_data_service.get_available_dates()
    
    def get_available_scanners(self) -> List[str]:
        """Get list of available scanners."""
        self._ensure_initialized()
        return self.scanner_service.get_available_scanners()
    
    def run_scanner(self, 
                   scanner_name: str, 
                   symbols: Optional[List[str]] = None,
                   lookback_periods: int = 50,
                   min_signal_strength: float = 0.1,
                   **kwargs) -> List[Dict[str, Any]]:
        """
        Run a specific scanner.
        
        Args:
            scanner_name: Name of scanner to run
            symbols: Optional list of symbols to scan
            lookback_periods: Number of periods to analyze
            min_signal_strength: Minimum signal strength threshold
            **kwargs: Additional scanner-specific parameters
            
        Returns:
            List of scan results as dictionaries
        """
        self._ensure_initialized()
        
        # Create scan criteria
        criteria = ScanCriteria(
            symbols=symbols,
            lookback_periods=lookback_periods,
            min_signal_strength=min_signal_strength,
            additional_filters=kwargs
        )
        
        # Execute scan
        results = self.scanner_service.execute_scan(scanner_name, criteria)
        
        # Convert to dictionaries for easier consumption
        return [result.to_dict() for result in results]
    
    def run_market_scan(self, 
                       scanner_names: Optional[List[str]] = None,
                       symbols: Optional[List[str]] = None,
                       lookback_periods: int = 50,
                       min_signal_strength: float = 0.1) -> Dict[str, List[Dict[str, Any]]]:
        """
        Run multiple scanners across the market.
        
        Args:
            scanner_names: List of scanner names (None for all)
            symbols: Optional list of symbols to scan
            lookback_periods: Number of periods to analyze
            min_signal_strength: Minimum signal strength threshold
            
        Returns:
            Dictionary mapping scanner names to their results
        """
        self._ensure_initialized()
        
        # Use all scanners if none specified
        if scanner_names is None:
            scanner_names = self.get_available_scanners()
        
        logger.info(f"Running market scan with {len(scanner_names)} scanners")
        
        # Execute concurrent scans
        results = self.scanner_service.execute_market_scan(
            scanner_names=scanner_names,
            symbols=symbols,
            lookback_periods=lookback_periods,
            min_signal_strength=min_signal_strength
        )
        
        # Convert results to dictionaries
        converted_results = {}
        for scanner_name, scan_results in results.items():
            converted_results[scanner_name] = [result.to_dict() for result in scan_results]
        
        return converted_results
    
    def get_symbol_data(self, 
                       symbol: str, 
                       start_date: Optional[str] = None,
                       end_date: Optional[str] = None,
                       limit: Optional[int] = None):
        """
        Get market data for a specific symbol.
        
        Args:
            symbol: Stock symbol
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            limit: Maximum number of records
            
        Returns:
            pandas DataFrame with OHLCV data
        """
        self._ensure_initialized()
        return self.market_data_service.get_symbol_data(
            symbol, start_date, end_date, limit
        )
    
    def get_market_summary(self, date_filter: Optional[str] = None, year: Optional[int] = None) -> Dict[str, Any]:
        """
        Get market summary statistics.
        
        Args:
            date_filter: Optional SQL date filter
            year: Optional year to filter the data
            
        Returns:
            Dictionary with market summary
        """
        self._ensure_initialized()
        summary_df = self.market_data_service.get_market_summary(date_filter, year)
        return summary_df.to_dict('records')
    
    def health_check(self) -> Dict[str, Any]:
        """
        Perform comprehensive health check.
        
        Returns:
            Dictionary with health status for all components
        """
        try:
            health_status = {
                'application': {
                    'status': 'healthy' if self._initialized else 'uninitialized',
                    'initialized': self._initialized,
                    'scanners_registered': self._scanners_registered
                }
            }
            
            if self._initialized:
                # Market data service health
                market_health = self.market_data_service.health_check()
                health_status['market_data_service'] = market_health
                
                # Scanner service health
                scanner_health = self.scanner_service.health_check()
                health_status['scanner_service'] = scanner_health
                
                # Overall status
                all_healthy = all(
                    component.get('status') in ['healthy', 'degraded'] 
                    for component in [market_health, scanner_health]
                )
                health_status['application']['status'] = 'healthy' if all_healthy else 'degraded'
            
            return health_status
            
        except Exception as e:
            logger.error(f"Health check failed: {e}")
            return {
                'application': {
                    'status': 'unhealthy',
                    'error': str(e)
                }
            }
    
    def get_scanner_metadata(self) -> Dict[str, Dict[str, Any]]:
        """Get metadata for all registered scanners."""
        self._ensure_initialized()
        return self.scanner_service.get_all_scanner_metadata()
    
    def cleanup(self):
        """Clean up resources and shutdown services."""
        logger.info("Shutting down trading application...")
        
        if self.scanner_service:
            self.scanner_service.shutdown()
        
        if self.market_data_service:
            self.market_data_service.clear_cache()
        
        self._initialized = False
        logger.info("Trading application shutdown completed")
    
    def _ensure_initialized(self):
        """Ensure the application is initialized."""
        if not self._initialized:
            raise RuntimeError("Trading application not initialized. Call initialize() first.")
    
    def __enter__(self):
        """Context manager entry."""
        if not self._initialized:
            self.initialize()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.cleanup()


# Convenience function for quick setup
def create_trading_app(hive_data_dir: str = "data_hive_5min", 
                      config: Optional[Dict[str, Any]] = None) -> TradingApplication:
    """
    Create and initialize a trading application.
    
    Args:
        hive_data_dir: Path to Hive-partitioned data
        config: Optional configuration
        
    Returns:
        Initialized TradingApplication instance
    """
    app = TradingApplication(hive_data_dir, config)
    success = app.initialize()
    
    if not success:
        raise RuntimeError("Failed to initialize trading application")
    
    return app