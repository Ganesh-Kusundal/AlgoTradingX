#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Scanner Application

Provides high-level application interface for managing and running scanners
with proper initialization, configuration, and result management.
"""

import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
import json
from pathlib import Path

from src.infrastructure.database_manager import initialize_database, get_database_manager, cleanup_database
from src.domain.services.market_data.scanner_registry import get_scanner_registry, ScannerFactory
from src.scanners.modernized_volume_spike_scanner import VolumeSpikeScanner
from src.scanners.modernized_support_resistance_scanner import SupportResistanceScanner

logger = logging.getLogger(__name__)

class ScannerApplication:
    """
    Main application class for scanner management and execution.
    
    Provides centralized management of:
    - Database connections
    - Scanner registration
    - Configuration management
    - Batch scanning operations
    - Result aggregation and analysis
    """
    
    def __init__(self, 
                 hive_data_dir: str = "data_hive_5min",
                 config_file: Optional[str] = None):
        """
        Initialize scanner application.
        
        Args:
            hive_data_dir: Path to Hive-partitioned data
            config_file: Optional configuration file path
        """
        self.hive_data_dir = hive_data_dir
        self.config_file = config_file
        self.config = self._load_config()
        self.registry = get_scanner_registry()
        self.factory = ScannerFactory(self.registry)
        self._initialized = False
        
        logger.info(f"ScannerApplication created with data dir: {hive_data_dir}")
    
    def initialize(self):
        """Initialize the application with database and scanner registration."""
        if self._initialized:
            logger.warning("Application already initialized")
            return
        
        try:
            # Initialize database
            initialize_database(
                hive_data_dir=self.hive_data_dir,
                memory_db=self.config.get('memory_db', True),
                cache_size_mb=self.config.get('cache_size_mb', 1024)
            )
            
            # Test database connection
            db_manager = get_database_manager()
            health = db_manager.health_check()
            
            if health['market_data']['status'] != 'healthy':
                raise Exception(f"Database health check failed: {health}")
            
            logger.info(f"Database initialized successfully - {health['market_data']['details']}")
            
            # Register built-in scanners
            self._register_builtin_scanners()
            
            self._initialized = True
            logger.info("Scanner application initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize scanner application: {e}")
            raise
    
    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from file or use defaults."""
        default_config = {
            'memory_db': True,
            'cache_size_mb': 1024,
            'scanners': {
                'volume_spike': {
                    'enabled': True,
                    'threshold': 2.0,
                    'lookback_days': 20,
                    'min_volume': 1000
                },
                'support_resistance': {
                    'enabled': True,
                    'lookback_days': 60,
                    'min_touches': 3,
                    'tolerance_pct': 1.0
                }
            }
        }
        
        if self.config_file and Path(self.config_file).exists():
            try:
                with open(self.config_file, 'r') as f:
                    file_config = json.load(f)
                    default_config.update(file_config)
                    logger.info(f"Loaded configuration from {self.config_file}")
            except Exception as e:
                logger.warning(f"Could not load config file {self.config_file}: {e}")
        
        return default_config
    
    def _register_builtin_scanners(self):
        """Register built-in scanners with the registry."""
        # Volume Spike Scanner
        self.registry.register(
            name="volume_spike",
            scanner_class=VolumeSpikeScanner,
            default_config=self.config['scanners']['volume_spike'],
            description="Detects volume spikes indicating increased market interest",
            category="volume",
            enabled=self.config['scanners']['volume_spike']['enabled']
        )
        
        # Support/Resistance Scanner
        self.registry.register(
            name="support_resistance",
            scanner_class=SupportResistanceScanner,
            default_config=self.config['scanners']['support_resistance'],
            description="Identifies support/resistance levels and potential breakouts",
            category="technical",
            enabled=self.config['scanners']['support_resistance']['enabled']
        )
        
        logger.info("Registered built-in scanners")
    
    def get_available_scanners(self) -> Dict[str, Dict[str, Any]]:
        """Get information about all available scanners."""
        scanners_info = {}
        
        for name, config in self.registry.get_all_scanner_info().items():
            scanners_info[name] = {
                'name': name,
                'description': config.description,
                'category': config.category,
                'enabled': config.enabled,
                'default_config': config.default_config
            }
        
        return scanners_info
    
    def run_scanner(self, 
                   scanner_name: str,
                   symbols: Optional[List[str]] = None,
                   config_override: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Run a specific scanner on symbols.
        
        Args:
            scanner_name: Name of scanner to run
            symbols: List of symbols (None for all)
            config_override: Override configuration
            
        Returns:
            List of scanner results
        """
        if not self._initialized:
            raise Exception("Application not initialized. Call initialize() first.")
        
        try:
            scanner = self.registry.get_scanner(scanner_name, config_override)
            
            if symbols:
                results = scanner.scan_symbols(symbols)
            else:
                results = scanner.scan_all_symbols()
            
            # Convert results to dictionaries for JSON serialization
            formatted_results = []
            for result in results:
                formatted_results.append({
                    'symbol': result.symbol,
                    'scanner_type': result.scanner_type,
                    'timestamp': result.timestamp.isoformat(),
                    'signal_strength': result.signal_strength,
                    'data': result.data,
                    'metadata': result.metadata
                })
            
            logger.info(f"Scanner {scanner_name}: Found {len(results)} signals")
            return formatted_results
            
        except Exception as e:
            logger.error(f"Error running scanner {scanner_name}: {e}")
            raise
    
    def run_scanner_suite(self, 
                         scanner_names: List[str],
                         symbols: Optional[List[str]] = None,
                         config_overrides: Optional[Dict[str, Dict[str, Any]]] = None) -> Dict[str, List[Dict[str, Any]]]:
        """
        Run multiple scanners as a suite.
        
        Args:
            scanner_names: List of scanner names to run
            symbols: List of symbols (None for all)
            config_overrides: Per-scanner configuration overrides
            
        Returns:
            Dictionary mapping scanner names to their results
        """
        if not self._initialized:
            raise Exception("Application not initialized. Call initialize() first.")
        
        config_overrides = config_overrides or {}
        results = {}
        
        for scanner_name in scanner_names:
            try:
                override_config = config_overrides.get(scanner_name)
                scanner_results = self.run_scanner(scanner_name, symbols, override_config)
                results[scanner_name] = scanner_results
            except Exception as e:
                logger.error(f"Error in scanner suite for {scanner_name}: {e}")
                results[scanner_name] = []
        
        return results
    
    def run_all_scanners(self, 
                        symbols: Optional[List[str]] = None,
                        enabled_only: bool = True) -> Dict[str, List[Dict[str, Any]]]:
        """
        Run all available scanners.
        
        Args:
            symbols: List of symbols (None for all)
            enabled_only: Only run enabled scanners
            
        Returns:
            Dictionary mapping scanner names to their results
        """
        scanner_names = self.registry.get_available_scanners(enabled_only=enabled_only)
        return self.run_scanner_suite(scanner_names, symbols)
    
    def get_market_overview(self, symbols: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Get comprehensive market overview using all scanners.
        
        Args:
            symbols: List of symbols to analyze
            
        Returns:
            Dictionary with market overview
        """
        if not self._initialized:
            raise Exception("Application not initialized. Call initialize() first.")
        
        # Run all scanners
        scanner_results = self.run_all_scanners(symbols)
        
        # Get database statistics
        db_manager = get_database_manager()
        with db_manager.get_connection() as adapter:
            if symbols:
                available_symbols = [s for s in symbols if s in adapter.get_available_symbols()]
            else:
                available_symbols = adapter.get_available_symbols()
            available_dates = adapter.get_available_dates()
        
        # Aggregate results
        total_signals = sum(len(results) for results in scanner_results.values())
        signals_by_scanner = {name: len(results) for name, results in scanner_results.items()}
        
        # Find top symbols by signal count
        symbol_signal_count = {}
        for results in scanner_results.values():
            for result in results:
                symbol = result['symbol']
                symbol_signal_count[symbol] = symbol_signal_count.get(symbol, 0) + 1
        
        top_symbols = sorted(symbol_signal_count.items(), key=lambda x: x[1], reverse=True)[:10]
        
        return {
            'overview': {
                'timestamp': datetime.now().isoformat(),
                'symbols_analyzed': len(available_symbols),
                'total_signals': total_signals,
                'scanners_run': len(scanner_results),
                'date_range': f"{min(available_dates)} to {max(available_dates)}" if available_dates else "No data"
            },
            'signals_by_scanner': signals_by_scanner,
            'top_symbols': [{'symbol': symbol, 'signal_count': count} for symbol, count in top_symbols],
            'detailed_results': scanner_results
        }
    
    def save_results(self, results: Dict[str, Any], filename: str):
        """
        Save results to file.
        
        Args:
            results: Results dictionary to save
            filename: Output filename
        """
        try:
            with open(filename, 'w') as f:
                json.dump(results, f, indent=2, default=str)
            logger.info(f"Results saved to {filename}")
        except Exception as e:
            logger.error(f"Error saving results to {filename}: {e}")
            raise
    
    def cleanup(self):
        """Cleanup application resources."""
        try:
            self.registry.clear_instances()
            cleanup_database()
            self._initialized = False
            logger.info("Scanner application cleaned up")
        except Exception as e:
            logger.warning(f"Error during cleanup: {e}")
    
    def __enter__(self):
        """Context manager entry."""
        self.initialize()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.cleanup()

# Convenience functions for quick usage
def create_scanner_app(hive_data_dir: str = "data_hive_5min", **kwargs) -> ScannerApplication:
    """
    Create and initialize a scanner application.
    
    Args:
        hive_data_dir: Path to Hive data directory
        **kwargs: Additional configuration
        
    Returns:
        Initialized ScannerApplication
    """
    app = ScannerApplication(hive_data_dir=hive_data_dir, **kwargs)
    app.initialize()
    return app

def quick_scan(scanner_name: str, 
               symbols: Optional[List[str]] = None,
               hive_data_dir: str = "data_hive_5min") -> List[Dict[str, Any]]:
    """
    Quick scan with automatic cleanup.
    
    Args:
        scanner_name: Scanner to run
        symbols: Symbols to scan
        hive_data_dir: Data directory
        
    Returns:
        List of results
    """
    with create_scanner_app(hive_data_dir) as app:
        return app.run_scanner(scanner_name, symbols)