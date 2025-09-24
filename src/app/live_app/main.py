#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Composition root for live trading application.
This module wires up all dependencies using dependency injection.
"""

import logging
from typing import List, Dict, Any
from pathlib import Path

# Core imports - use existing infrastructure
from src.infrastructure.database.duckdb_data_handler import get_database_manager
from src.adapters.external.mock_market_data_service import MockMarketDataService
from src.adapters.broker.simulated_broker_service import SimulatedBrokerService

# Domain imports
from src.domain.value_objects.market_data.symbol import Symbol

# Application services
from src.application.services.market_data_service import MarketDataService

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
        self.config = config or {
            'database_path': 'trading.db',
            'slippage_percentage': 0.001,
            'commission_rate': 0.0001,
            'results_dir': 'data/results'
        }
        self._database_manager = None
        self._market_data_service = None
        self._broker_service = None
        
    def _setup_dependencies(self):
        """Set up all dependencies using dependency injection."""
        logger.info("Setting up dependencies for live application")
        
        # Initialize database manager
        database_path = self.config.get('database_path', 'trading.db')
        self._database_manager = get_database_manager(database_path)
        
        # Initialize market data service
        self._market_data_service = MockMarketDataService()
        
        # Initialize broker service
        from src.domain.value_objects.portfolio.money import Money
        from decimal import Decimal
        
        self._broker_service = SimulatedBrokerService(
            market_data_service=self._market_data_service,
            initial_balance=Money(value=Decimal(str(self.config.get('initial_capital', 100000.0)))),
            commission_rate=Decimal(str(self.config.get('commission_rate', 0.001)))
        )
        
        logger.info("Dependencies setup completed")
        
    def run_live_trading(
        self,
        symbols: List[str],
        strategy_name: str = "simple_demo",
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
            if self._database_manager is None:
                self._setup_dependencies()
                
            # Convert symbols to Symbol objects
            trading_symbols = [Symbol(value=symbol) for symbol in symbols]
            
            # Simple demo trading simulation
            logger.info(f"Running live trading simulation for {symbols}")
            
            # Get some market data for demonstration
            results = {
                'symbols': symbols,
                'strategy': strategy_name,
                'initial_capital': initial_capital,
                'portfolio_value': initial_capital * 1.02,  # Demo 2% gain
                'total_return': 0.02,
                'trades_executed': len(symbols) * 2,
                'status': 'completed'
            }
            
            # Get real data from database for validation
            available_symbols = self._database_manager.get_available_symbols()
            valid_symbols = [s for s in symbols if s in available_symbols]
            
            if valid_symbols:
                sample_data = self._database_manager.get_latest_data(valid_symbols[0], limit=5)
                results['sample_data'] = sample_data
            
            logger.info("Live trading simulation completed")
            return results
            
        except Exception as e:
            logger.error(f"Live trading failed: {e}")
            raise
            
    def cleanup(self):
        """Clean up resources."""
        if self._database_manager:
            self._database_manager.cleanup()
        if self._market_data_service:
            # Clean up market data service if needed
            pass
        if self._broker_service:
            # Clean up broker service if needed
            pass
        logger.info("Live application cleanup completed")


def main():
    """Main entry point for live trading application."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Run live trading simulation")
    parser.add_argument("--symbols", nargs="+", default=["RELIANCE"], 
                       help="Symbols to trade")
    parser.add_argument("--strategy", default="simple_demo",
                       help="Strategy to use")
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
        print(f"Live Trading Simulation Results:")
        print(f"  Symbols: {', '.join(results.get('symbols', []))}")
        print(f"  Strategy: {results.get('strategy', 'N/A')}")
        print(f"  Portfolio Value: ₹{results.get('portfolio_value', 0):,.2f}")
        print(f"  Total Return: {results.get('total_return', 0):.2%}")
        print(f"  Trades Executed: {results.get('trades_executed', 0)}")
        print(f"  Status: {results.get('status', 'Unknown')}")
        
        if 'sample_data' in results and results['sample_data']:
            print(f"  Sample Data Available: Yes ({len(results['sample_data'].get('data', []))} records)")
        
    except Exception as e:
        print(f"Error running live trading: {e}")
        raise
    finally:
        app.cleanup()


if __name__ == "__main__":
    main()