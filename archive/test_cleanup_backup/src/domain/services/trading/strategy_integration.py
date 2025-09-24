from src.infrastructure.dependency_injection.container import container
from src.domain.interfaces.data_gateway_interface import IDataGateway
from src.domain.interfaces.portfolio_manager_interface import IPortfolioManager
from src.domain.interfaces.strategy_executor_interface import IStrategyExecutor
from src.domain.interfaces.risk_manager_interface import IRiskManager
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# strategy_integration.py - Strategy Integration with EventDrivenBacktester

"""
Strategy Integration Layer for Event-Driven Backtesting

This module provides integration between trading strategies (like MovingAverageCrossoverStrategy)
and the EventDrivenBacktester using the DuckDBDataHandler.

Key Features:
- Bridges strategy interface to event-driven architecture
- Integrates DuckDBDataHandler with strategy requirements
- Provides strategy event processing for backtesting
- Supports multiple strategies and symbols
- Real-time performance monitoring

Usage:
    integrator = StrategyIntegrator(['RELIANCE', 'TCS'])
    backtester = EventDrivenBacktester(None  # Use DatabaseManager)
    integrator.add_strategy(MovingAverageCrossoverStrategy, short_window=50, long_window=200)
    results = backtester.run_backtest('2024-01-01', '2024-01-31', strategy_integrator=integrator)
"""

from __future__ import annotations
import logging
from typing import Dict, List, Any, Type
import queue
from src.domain.value_objects.execution.event import MarketEvent, SignalEvent
from src.infrastructure.database.duckdb_data_handler import DuckDBDataHandler
from src.domain.services.trading.strategy import Strategy

logger = logging.getLogger(__name__)


class StrategyIntegrator:
    """
    Integrates trading strategies with the event-driven backtesting engine.

    Provides the bridge between strategies (like MovingAverageCrossoverStrategy)
    and the EventDrivenBacktester, handling data feeding and signal generation.
    """

    def __init__(self, symbol_list: List[str]):
        """
        Initialize Strategy Integrator.

        Args:
            symbol_list: List of symbols to trade
        """
        self.symbol_list = symbol_list
        # Use DatabaseManager instead of direct database path
        from src.infrastructure.database_manager import get_database_manager
        self.db_manager = get_database_manager("/Users/apple/Downloads/data_hive_5min")

        # Data handler for strategies - using DatabaseManager
        self.data_handler = DuckDBDataHandler(None, symbol_list)  # Updated to use DatabaseManager

        # Strategy instances
        self.strategies: List[Strategy] = []

        # Events queue for strategies
        self.events_queue = queue.Queue()

        # Performance tracking
        self.signals_generated = 0
        self.signals_processed = 0

        logger.info(f"StrategyIntegrator initialized with {len(symbol_list)} symbols")

    def add_strategy(self, strategy_class: Type[Strategy], **kwargs) -> None:
        """
        Add a strategy to the integrator.

        Args:
            strategy_class: Strategy class (e.g., MovingAverageCrossoverStrategy)
            **kwargs: Strategy initialization parameters
        """
        try:
            # Create strategy instance
            strategy = strategy_class(self.data_handler, self.events_queue, **kwargs)
            self.strategies.append(strategy)
            logger.info(f"Added strategy: {strategy_class.__name__}")
        except Exception as e:
            logger.error(f"Failed to add strategy {strategy_class.__name__}: {e}")
            raise

    def process_market_event(self, market_event: MarketEvent) -> List[SignalEvent]:
        """
        Process a market event through all strategies.

        Args:
            market_event: Market event with price data

        Returns:
            List of generated signal events
        """
        generated_signals = []

        try:
            for strategy in self.strategies:
                # Call strategy's calculate_signals method
                new_signals = strategy.calculate_signals(market_event)

                if new_signals:
                    # Convert to SignalEvent format if needed
                    if isinstance(new_signals, list):
                        for signal in new_signals:
                            if isinstance(signal, SignalEvent):
                                generated_signals.append(signal)
                                self.signals_generated += 1
                    else:
                        # Single signal
                        if isinstance(new_signals, SignalEvent):
                            generated_signals.append(new_signals)
                            self.signals_generated += 1

        except Exception as e:
            logger.error(f"Error processing market event: {e}")

        self.signals_processed += len(generated_signals)
        return generated_signals

    def get_strategy_stats(self) -> Dict[str, Any]:
        """Get strategy performance statistics."""
        return {
            'strategies_count': len(self.strategies),
            'symbols_traded': len(self.symbol_list),
            'signals_generated': self.signals_generated,
            'signals_processed': self.signals_processed,
            'data_handler_ready': self.data_handler is not None
        }

    def close(self) -> None:
        """Clean up resources."""
        if hasattr(self.data_handler, 'close_connection'):
            self.data_handler.close_connection()
        logger.info("StrategyIntegrator closed")


class MovingAverageCrossoverIntegrator(StrategyIntegrator):
    """
    Specialized integrator for Moving Average Crossover strategies.

    Provides optimized integration for MAC strategies with your database.
    """

    def __init__(self, symbol_list: List[str],
                 db_path: str = None  # Use DatabaseManager,
                 short_window: int = 50,
                 long_window: int = 200):
        """
        Initialize MAC integrator.

        Args:
            symbol_list: List of symbols to trade
            db_path: Path to DuckDB database
            short_window: Short MA window (default: 50)
            long_window: Long MA window (default: 200)
        """
        super().__init__(symbol_list, db_path)

        # Import and add MAC strategy
        from src.strategies.ma_crossover import MovingAverageCrossoverStrategy
        self.add_strategy(MovingAverageCrossoverStrategy,
                         short_window=short_window,
                         long_window=long_window)

        logger.info("MovingAverageCrossoverIntegrator initialized")
        logger.info(f"  - Short window: {short_window}")
        logger.info(f"  - Long window: {long_window}")
        logger.info(f"  - Symbols: {len(symbol_list)}")


# Test integration
if __name__ == '__main__':
    """
    Test strategy integration with your existing database.
    """
    logging.basicConfig(level=logging.INFO)

    try:
        # Test with your real database
        symbol_list = ['RELIANCE', 'TCS', 'HDFCBANK']
        integrator = MovingAverageCrossoverIntegrator(symbol_list)

        logger.info("✅ Strategy integration test setup complete")
        logger.info(f"   Symbols: {integrator.symbol_list}")
        logger.info(f"   Strategies: {len(integrator.strategies)}")

        # Test data handler
        close_data = integrator.data_handler.get_latest_bars_values('RELIANCE', 'close', N=10)
        logger.info(f"✅ Data access test: {len(close_data) if close_data else 0} bars retrieved")

        # Test strategy processing
        test_event = MarketEvent(
            timestamp='2024-01-15 10:00:00',
            symbol='RELIANCE',
            data={'close': 1000.0}
        )

        signals = integrator.process_market_event(test_event)
        logger.info(f"✅ Signal processing test: {len(signals)} signals generated")

        integrator.close()
        logger.info("✅ Strategy integration test completed successfully")

    except Exception as e:
        logger.error(f"❌ Integration test failed: {e}")
        raise
