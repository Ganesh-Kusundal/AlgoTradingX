#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Composition root for live trading application.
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

# Adapter imports
# Note: In a real system, these would be live adapters
from src.adapters.data.duckdb_adapter import DuckDBMarketDataAdapter
from src.adapters.broker.simulated_broker_adapter import SimulatedBrokerAdapter
from src.adapters.storage.file_storage_adapter import FileStorageAdapter

# Domain imports
from src.domain.value_objects import TradingSymbol, Timestamp

# Strategy imports
from src.strategies.ma_crossover_strategy import SimpleMACrossoverStrategy
from src.strategies.mean_reversion_strategy import MeanReversionStrategy

# Configuration
from src.config.settings import Settings

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class LiveApplication:
    """Live trading application composition root."""
    
    def __init__(self, config: Dict[str, Any] = None):
        """Initialize live application with dependency injection."""
        self.config = config or Settings().dict()
        self._engine: TradingEngine = None
        self._market_data_adapter: MarketDataPort = None
        self._broker_adapter: BrokerPort = None
        self._storage_adapter: StoragePort = None
        
    def _setup_dependencies(self):
        """Set up all dependencies using dependency injection."""
        logger.info("Setting up dependencies for live application")
        
        # Initialize adapters
        database_path = self.config.get('database_path', 'data/trading.db')
        self._market_data_adapter = DuckDBMarketDataAdapter(database_path)
        
        self._broker_adapter = SimulatedBrokerAdapter(
            market_data_port=self._market_data_adapter,
            slippage_percentage=self.config.get('slippage_percentage', 0.001),
            commission_rate=self.config.get('commission_rate', 0.0001)
        )
        
        results_dir = self.config.get('results_dir', 'data/results')
        Path(results_dir).mkdir(parents=True, exist_ok=True)
        self._storage_adapter = FileStorageAdapter(results_dir)
        
        # Initialize engine with injected dependencies
        self._engine = TradingEngine(
            market_data_port=self._market_data_adapter,
            broker_port=self._broker_adapter,
            storage_port=self._storage_adapter,
            config=self.config
        )
        
        logger.info("Dependencies setup completed")
        
    def run_live_trading(
        self,
        symbols: List[str],
        strategy_name: str = "ma_crossover",
        initial_capital: float = 100000.0
    ) -> Dict[str, Any]:
        """
        Run live trading with the specified parameters.
        
        Args:
            symbols: List of symbols to trade
            strategy_name: Name of strategy to use
            initial_capital: Initial capital for trading
            
        Returns:
            Dictionary with trading results
        """
        try:
            # Set up dependencies if not already done
            if self._engine is None:
                self._setup_dependencies()
                
            # Convert symbols to TradingSymbol objects
            trading_symbols = [TradingSymbol(symbol) for symbol in symbols]
            
            # Select strategy
            strategies = {
                "ma_crossover": SimpleMACrossoverStrategy,
                "mean_reversion": MeanReversionStrategy
            }
            
            if strategy_name not in strategies:
                raise ValueError(f"Unknown strategy: {strategy_name}")
                
            strategy_class = strategies[strategy_name]
            
            # Run live trading (simulated in this example)
            logger.info(f"Running live trading for {symbols}")
            results = self._engine.run_live_trading(
                symbols=trading_symbols,
                strategy_class=strategy_class,
                initial_capital=initial_capital
            )
            
            # Store results
            self._storage_adapter.save_backtest_results(results)
            
            logger.info("Live trading session completed")
            return results
            
        except Exception as e:
            logger.error(f"Live trading failed: {e}")
            raise
            
    def cleanup(self):
        """Clean up resources."""
        if hasattr(self._market_data_adapter, 'close'):
            self._market_data_adapter.close()
        if hasattr(self._broker_adapter, 'close'):
            self._broker_adapter.close()
        logger.info("Live application cleanup completed")


def main():
    """Main entry point for live trading application."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Run live trading")
    parser.add_argument("--symbols", nargs="+", default=["AXISBANK"], 
                       help="Symbols to trade")
    parser.add_argument("--strategy", default="ma_crossover",
                       help="Strategy to use (ma_crossover, mean_reversion)")
    parser.add_argument("--capital", type=float, default=100000.0,
                       help="Initial capital")
    
    args = parser.parse_args()
    
    # Create application
    app = LiveApplication()
    
    try:
        # Run live trading
        results = app.run_live_trading(
            symbols=args.symbols,
            strategy_name=args.strategy,
            initial_capital=args.capital
        )
        
        # Print results
        print(f"Live Trading Results:")
        print(f"  Portfolio Value: {results.get('portfolio_value', 0):.2f}")
        print(f"  Total Return: {results.get('total_return', 0):.2%}")
        print(f"  Trades Executed: {results.get('trades_executed', 0)}")
        
    except Exception as e:
        print(f"Error running live trading: {e}")
        raise
    finally:
        app.cleanup()


if __name__ == "__main__":
    main()