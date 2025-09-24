#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Clean Unified Engine - Refactored from God Class
Follows Single Responsibility Principle
"""

from typing import List, Dict, Any, Optional
from datetime import datetime
import logging

# Domain imports
from src.domain.value_objects import TradingSymbol, Timestamp
from src.domain.exceptions import TradingSystemError

# Component imports (separated from God class)
from .engine_config import EngineMode, RunConfig, RunResults
from .backtest_clock import BacktestClock
from .snapshot_manager import DeterministicSnapshot
from src.infrastructure.adapters.registry_manager import RegistryManager

# Strategy and data imports
from src.infrastructure.adapters.unified_strategy_interface import BaseStrategy, StrategyContext
from src.infrastructure.adapters.unified_data_gateway import DataGateway, DuckDBDataGateway
from src.domain.entities.execution.order_state_machine import OrderStateMachine
from src.domain.entities.portfolio.production_portfolio import Portfolio

logger = logging.getLogger(__name__)


class UnifiedEngine:
    """
    Clean Unified Engine - Coordinates components without business logic.
    
    SINGLE RESPONSIBILITY: Coordinate trading engine components.
    
    This class ONLY coordinates other components - it has NO business logic.
    All complex logic is delegated to focused components.
    """
    
    def __init__(self, config: Dict[str, Any], registry_manager: RegistryManager):
        """Initialize engine with dependency injection (no global state)."""
        self.config = config
        self.mode = EngineMode(config.get('mode', 'backtest'))
        self.registry_manager = registry_manager  # Injected, not global
        
        # Initialize focused components
        self.data_gateway = self._create_data_gateway()
        self.order_machine = OrderStateMachine()
        self.portfolio = self._create_portfolio()
        self.strategies: List[BaseStrategy] = []
        
        # Backtest-specific components (created only when needed)
        self.snapshot_manager = DeterministicSnapshot()
        self.clock: Optional[BacktestClock] = None
        self.run_results: Optional[RunResults] = None
        
        # Performance tracking
        self.start_time: Optional[datetime] = None
        
        logger.info(f"UnifiedEngine initialized in {self.mode} mode")
    
    def _create_data_gateway(self) -> DataGateway:
        """Create appropriate data gateway for mode."""
        if self.mode == EngineMode.BACKTEST:
            return DuckDBDataGateway(self.config.get('database_path', 'data/trading.db'))
        else:
            # Would integrate with live data sources
            return DuckDBDataGateway()
    
    def _create_portfolio(self) -> Portfolio:
        """Create portfolio with risk management."""
        initial_cash = self.config.get('initial_cash', 1000000)
        return Portfolio(initial_cash, self.config)
    
    def add_strategy(self, strategy: BaseStrategy) -> None:
        """Add strategy to engine."""
        self.strategies.append(strategy)
        logger.info(f"Added strategy: {strategy.__class__.__name__}")
    
    def run_backtest(
        self,
        symbols: List[TradingSymbol],
        start_time: Timestamp,
        end_time: Timestamp,
        strategies: List[BaseStrategy]
    ) -> RunResults:
        """Run backtest using focused components."""
        
        # Create deterministic snapshot using snapshot manager
        snapshot_id = self.snapshot_manager.create_snapshot(
            symbols, start_time, end_time, self.data_gateway
        )
        
        # Create run configuration
        config = RunConfig(
            run_id=f"bt_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            mode=EngineMode.BACKTEST,
            symbols=symbols,
            start_time=start_time,
            end_time=end_time,
            strategies=[{'name': s.__class__.__name__} for s in strategies],
            data_config=self.config.get('data_config', {}),
            risk_config=self.config.get('risk_config', {}),
            execution_config=self.config.get('execution_config', {}),
            snapshot_id=snapshot_id,
            config_hash=None,  # Will be calculated
            random_seed=self.config.get('random_seed', 42)
        )
        
        # Calculate config hash
        config = RunConfig(
            **config.__dict__,
            config_hash=config.calculate_hash()
        )
        
        # Initialize run results
        self.run_results = RunResults(config=config)
        
        # Setup backtest clock (focused component)
        self.clock = BacktestClock(start_time, end_time)
        
        # Initialize strategies with context
        ctx = StrategyContext(
            mode='backtest',
            config=self.config,
            portfolio_state={}
        )
        
        for strategy in strategies:
            strategy.on_start(ctx)
        
        # Main execution loop (delegated to components)
        self.start_time = datetime.now()
        
        try:
            self._execute_backtest_loop(strategies, ctx)
            
        except Exception as e:
            logger.error(f"Backtest execution error: {e}")
            self.run_results.add_error(str(e))
            raise TradingSystemError(f"Backtest failed: {e}")
        
        finally:
            # Cleanup strategies
            for strategy in strategies:
                strategy.on_stop(ctx)
        
        # Finalize results
        self.run_results.end_time = datetime.now()
        logger.info(f"Backtest completed: {self.run_results.total_trades} trades")
        
        return self.run_results
    
    def _execute_backtest_loop(self, strategies: List[BaseStrategy], ctx: StrategyContext) -> None:
        """Execute main backtest loop using focused components."""
        
        while not self.clock.is_finished():
            current_time = self.clock.get_current_time()
            
            # Get market data for current time
            # This would be delegated to data gateway
            market_data = self.data_gateway.get_data_at_time(current_time)
            
            if market_data:
                # Process data through strategies
                for strategy in strategies:
                    try:
                        signals = strategy.on_bar(market_data)
                        self.run_results.signals_generated += len(signals)
                        
                        # Process signals through order machine
                        for signal in signals:
                            order = self._convert_signal_to_order(signal)
                            if order:
                                self.order_machine.submit_order(order)
                                self.run_results.orders_placed += 1
                        
                    except Exception as e:
                        logger.error(f"Strategy {strategy.__class__.__name__} error: {e}")
                        self.run_results.add_error(f"Strategy error: {e}")
            
            # Advance clock
            self.clock.advance()
            
            # Update progress (every 1000 steps to avoid spam)
            if self.clock.get_current_time().value.minute % 10 == 0:
                progress = self.clock.get_progress()
                logger.debug(f"Backtest progress: {progress:.1%}")
    
    def _convert_signal_to_order(self, signal) -> Optional[Any]:
        """Convert strategy signal to order (simplified)."""
        # This would use the order state machine
        # For now, return None as placeholder
        return None
    
    def run_paper_trading(self) -> RunResults:
        """Run paper trading mode."""
        # Would implement paper trading logic
        raise NotImplementedError("Paper trading not yet implemented")
    
    def run_live_trading(self) -> RunResults:
        """Run live trading mode."""
        # Would implement live trading logic
        raise NotImplementedError("Live trading not yet implemented")
    
    def get_engine_status(self) -> Dict[str, Any]:
        """Get current engine status."""
        return {
            'mode': self.mode,
            'strategies_count': len(self.strategies),
            'is_running': self.start_time is not None,
            'registry_status': self.registry_manager.get_registry_status(),
            'clock_progress': self.clock.get_progress() if self.clock else 0.0
        }

