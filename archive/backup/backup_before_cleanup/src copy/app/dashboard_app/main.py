#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Composition root for dashboard application.
This module wires up all dependencies for the dashboard.
"""

import logging
from typing import List, Dict, Any
from pathlib import Path

# Core imports
from src.application.ports.market_data_port import MarketDataPort
from src.application.ports.storage_port import StoragePort

# Adapter imports
from src.adapters.data.duckdb_adapter import DuckDBMarketDataAdapter
from src.adapters.storage.file_storage_adapter import FileStorageAdapter

# Domain imports
from src.domain.value_objects import TradingSymbol

# Configuration
from src.application.ports.configuration_port import ConfigurationPort
from src.infrastructure.configuration.configuration_factory import ConfigurationFactory
from src.infrastructure.configuration.typed_configuration import SystemConfiguration

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class DashboardApplication:
    """Dashboard application composition root."""
    
    def __init__(self, config_port: ConfigurationPort = None):
        """Initialize dashboard application with dependency injection."""
        self.config_port = config_port or ConfigurationFactory.create_default_configuration()
        self.system_config = SystemConfiguration.from_config_port(self.config_port)
        self._market_data_adapter: MarketDataPort = None
        self._storage_adapter: StoragePort = None
        
    def _setup_dependencies(self):
        """Set up all dependencies using dependency injection."""
        logger.info("Setting up dependencies for dashboard application")
        
        # Initialize adapters using configuration
        database_path = self.system_config.database.path
        self._market_data_adapter = DuckDBMarketDataAdapter(database_path)
        
        results_dir = self.system_config.market_data.data_directory + '/results'
        self._storage_adapter = FileStorageAdapter(results_dir)
        
        logger.info("Dependencies setup completed")
        
    def get_market_data(self, symbols: List[str], limit: int = 100) -> Dict[str, Any]:
        """
        Get market data for symbols.
        
        Args:
            symbols: List of symbols to get data for
            limit: Number of data points to retrieve
            
        Returns:
            Dictionary with market data
        """
        try:
            # Set up dependencies if not already done
            if self._market_data_adapter is None:
                self._setup_dependencies()
                
            # Convert symbols to TradingSymbol objects
            trading_symbols = [TradingSymbol(symbol) for symbol in symbols]
            
            # Get market data
            market_data = self._market_data_adapter.get_latest_data(trading_symbols, limit)
            
            logger.info(f"Retrieved market data for {len(symbols)} symbols")
            return market_data
            
        except Exception as e:
            logger.error(f"Error getting market data: {e}")
            raise
            
    def get_backtest_results(self, run_id: str = None) -> Dict[str, Any]:
        """
        Get backtest results.
        
        Args:
            run_id: ID of specific backtest run to retrieve
            
        Returns:
            Dictionary with backtest results
        """
        try:
            # Set up dependencies if not already done
            if self._storage_adapter is None:
                self._setup_dependencies()
                
            if run_id:
                # Get specific run
                results = self._storage_adapter.load_backtest_results(run_id)
            else:
                # Get latest run (simplified implementation)
                results = {}
                
            return results
            
        except Exception as e:
            logger.error(f"Error getting backtest results: {e}")
            raise
            
    def get_available_symbols(self) -> List[str]:
        """
        Get list of available symbols.
        
        Returns:
            List of available symbols
        """
        try:
            # Set up dependencies if not already done
            if self._market_data_adapter is None:
                self._setup_dependencies()
                
            # This is a simplified implementation
            # In a real system, you'd query the data source for available symbols
            return ["AXISBANK", "HDFC", "RELIANCE", "TCS", "INFY"]
            
        except Exception as e:
            logger.error(f"Error getting available symbols: {e}")
            return []
            
    def cleanup(self):
        """Clean up resources."""
        if hasattr(self._market_data_adapter, 'close'):
            self._market_data_adapter.close()
        logger.info("Dashboard application cleanup completed")


def main():
    """Main entry point for dashboard application."""
    # Use presentation adapter for output formatting - separation of concerns
    from src.adapters.presentation.dashboard_presenter import DashboardPresenter
    presenter = DashboardPresenter()
    
    # Create application
    app = DashboardApplication()
    
    try:
        # Get available symbols
        symbols = app.get_available_symbols()
        
        # Get market data for first symbol
        market_data = {}
        if symbols:
            market_data = app.get_market_data([symbols[0]], limit=10)
        
        # Let presentation adapter handle ALL formatting concerns
        dashboard_data = {
            'available_symbols': symbols,
            'market_data': market_data,
            'timestamp': 'now'
        }
        
        # Format for CLI display
        formatted_output = presenter.format_api_response(dashboard_data, success=True, message="Dashboard data retrieved")
        print("Dashboard Application")
        print("=" * 50)
        print(formatted_output)
                
    except Exception as e:
        error_response = presenter.format_api_response({}, success=False, message=f"Error: {e}")
        print(error_response)
        raise
    finally:
        app.cleanup()


if __name__ == "__main__":
    main()