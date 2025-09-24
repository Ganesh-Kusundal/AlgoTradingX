#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Composition root for backtest application.
This module wires up all dependencies using dependency injection.
"""

import logging
from typing import List, Dict, Any
from pathlib import Path

# Core imports
from src.infrastructure.adapters.trading_engine import TradingEngine
from src.application.ports.market_data_port import MarketDataPort
from src.application.ports.broker_port import BrokerPort
from src.application.ports.storage_port import StoragePort
from src.application.ports.event_bus_port import EventBusPort
from src.application.ports.risk_management_port import RiskManagementPort

# Adapter imports
from src.adapters.data.duckdb_adapter import DuckDBMarketDataAdapter
from src.adapters.broker.simulated_broker_adapter import SimulatedBrokerAdapter
from src.adapters.storage.file_storage_adapter import FileStorageAdapter

# Domain imports
from src.domain.value_objects import TradingSymbol, Timestamp

# Strategy imports
from src.strategies.ma_crossover_strategy import SimpleMACrossoverStrategy
from src.strategies.mean_reversion_strategy import MeanReversionStrategy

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


class BacktestApplication:
    """Backtest application composition root."""
    
    def __init__(self, config_port: ConfigurationPort = None):
        """Initialize backtest application with dependency injection."""
        self.config_port = config_port or ConfigurationFactory.create_default_configuration()
        self.system_config = SystemConfiguration.from_config_port(self.config_port)
        self._engine: TradingEngine = None
        self._market_data_adapter: MarketDataPort = None
        self._broker_adapter: BrokerPort = None
        self._storage_adapter: StoragePort = None
        self._event_bus: EventBusPort = None
        self._risk_manager: RiskManagementPort = None
        
    def _setup_dependencies(self):
        """Set up all dependencies using dependency injection."""
        logger.info("Setting up dependencies for backtest application")
        
        # Initialize adapters using configuration
        database_path = self.system_config.database.path
        self._market_data_adapter = DuckDBMarketDataAdapter(database_path)
        
        self._broker_adapter = SimulatedBrokerAdapter(
            market_data_port=self._market_data_adapter,
            slippage_percentage=float(self.system_config.broker.slippage_per_trade),
            commission_rate=float(self.system_config.broker.commission_per_trade)
        )
        
        results_dir = self.system_config.market_data.data_directory + '/results'
        Path(results_dir).mkdir(parents=True, exist_ok=True)
        self._storage_adapter = FileStorageAdapter(results_dir)
        
        # Initialize engine with injected dependencies
        self._engine = TradingEngine(
            market_data_port=self._market_data_adapter,
            broker_port=self._broker_adapter,
            storage_port=self._storage_adapter,
            config=self.config_port.get_all_keys()  # Pass configuration keys for compatibility
        )
        
        logger.info("Dependencies setup completed")
        
    def run_backtest(
        self,
        symbols: List[str],
        start_date: str,
        end_date: str,
        strategy_name: str = "ma_crossover",
        initial_capital: float = 100000.0
    ) -> Dict[str, Any]:
        """
        Run a backtest with the specified parameters.
        
        Args:
            symbols: List of symbols to trade
            start_date: Start date for backtest (YYYY-MM-DD)
            end_date: End date for backtest (YYYY-MM-DD)
            strategy_name: Name of strategy to use
            initial_capital: Initial capital for backtest
            
        Returns:
            Dictionary with backtest results
        """
        try:
            # Set up dependencies if not already done
            if self._engine is None:
                self._setup_dependencies()
                
            # Convert symbols to TradingSymbol objects
            trading_symbols = [TradingSymbol(symbol) for symbol in symbols]
            
            # Convert dates to Timestamp objects
            start_timestamp = Timestamp.from_string(start_date)
            end_timestamp = Timestamp.from_string(end_date)
            
            # Select strategy
            strategies = {
                "ma_crossover": SimpleMACrossoverStrategy,
                "mean_reversion": MeanReversionStrategy
            }
            
            if strategy_name not in strategies:
                raise ValueError(f"Unknown strategy: {strategy_name}")
                
            strategy_class = strategies[strategy_name]
            
            # Run backtest
            logger.info(f"Running backtest for {symbols} from {start_date} to {end_date}")
            results = self._engine.run_backtest(
                symbols=trading_symbols,
                start_date=start_timestamp,
                end_date=end_timestamp,
                strategy_class=strategy_class,
                initial_capital=initial_capital
            )
            
            # Store results
            self._storage_adapter.save_backtest_results(results)
            
            logger.info("Backtest completed successfully")
            return results
            
        except Exception as e:
            logger.error(f"Backtest failed: {e}")
            raise
            
    def cleanup(self):
        """Clean up resources."""
        if hasattr(self._market_data_adapter, 'close'):
            self._market_data_adapter.close()
        if hasattr(self._broker_adapter, 'close'):
            self._broker_adapter.close()
        logger.info("Backtest application cleanup completed")


def main():
    """Main entry point for backtest application."""
    import argparse
    from datetime import datetime
    
    parser = argparse.ArgumentParser(description="Run backtest")
    parser.add_argument("--symbols", nargs="+", default=["AXISBANK"], 
                       help="Symbols to trade")
    parser.add_argument("--start-date", default="2024-01-01",
                       help="Start date (YYYY-MM-DD)")
    parser.add_argument("--end-date", default="2024-03-31",
                       help="End date (YYYY-MM-DD)")
    parser.add_argument("--strategy", default="ma_crossover",
                       help="Strategy to use (ma_crossover, mean_reversion)")
    parser.add_argument("--capital", type=float, default=100000.0,
                       help="Initial capital")
    
    args = parser.parse_args()
    
    # Create application
    app = BacktestApplication()
    
    try:
        # Run backtest
        results = app.run_backtest(
            symbols=args.symbols,
            start_date=args.start_date,
            end_date=args.end_date,
            strategy_name=args.strategy,
            initial_capital=args.capital
        )
        
        # Use presentation adapter for output formatting - separation of concerns
        from src.adapters.presentation.backtest_presenter import BacktestPresenter
        presenter = BacktestPresenter()
        
        # Let presentation adapter handle ALL formatting concerns
        formatted_output = presenter.format_backtest_results_cli(results)
        print(formatted_output)
        
    except Exception as e:
        print(f"Error running backtest: {e}")
        raise
    finally:
        app.cleanup()


if __name__ == "__main__":
    main()