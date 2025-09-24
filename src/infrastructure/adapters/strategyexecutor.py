#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
StrategyExecutor - Strategy Execution
Extracted from UnifiedEngine to follow Single Responsibility Principle
"""

import abc
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional, Iterator, Union, Callable
from dataclasses import dataclass, field
from datetime import datetime, timedelta
import hashlib
import json
import os
from pathlib import Path
from src.domain.value_objects import TradingSymbol, Timestamp, Price, Quantity
from src.config.constants import TradingConstants
from src.domain.exceptions import TradingSystemError
from src.infrastructure.adapters.unified_strategy_interface import BaseStrategy, StrategyContext, Signal, Bar, Tick, Order, SignalType, OrderType, TimeInForce
from src.infrastructure.adapters.unified_data_gateway import DataGateway, DuckDBDataGateway, BarBuilder, MarketDataPoint, Timeframe, DataMode, DataSubscription
from src.domain.services.risk.cost_slippage_modeling import SlippageModel, CostModel, FillSimulator, MicrostructureModel
from src.domain.entities.trading.order_state_machine import OrderStateMachine, CommandDeduplicator, OrderValidator, OrderCommand, Order, Fill
from src.domain.entities.portfolio.production_portfolio import Portfolio, RiskManager, PositionSizer

import logging

logger = logging.getLogger(__name__)


class StrategyExecutor:
    """
    SINGLE RESPONSIBILITY: Strategy Execution
    
    This class handles only strategy execution concerns.
    Extracted from UnifiedEngine to improve maintainability and testability.
    """
    
    def __init__(self, config: Dict[str, Any]):
        """Initialize strategyexecutor."""
        self.config = config
        logger.info(f"StrategyExecutor initialized")
    
    def add_strategy(self, strategy: BaseStrategy) -> None:
        """Add strategy to engine."""
        self.strategies.append(strategy)

    def run_backtest(
    self,
    symbols: List[TradingSymbol],
    start_time: Timestamp,
    end_time: Timestamp,
    strategies: List[BaseStrategy]
) -> RunResults:
        """Run complete backtest with deterministic execution."""

        # Create deterministic snapshot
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
        config_hash=self._calculate_config_hash(),
        random_seed=self.config.get('random_seed', 42)
    )

    # Initialize run results
    self.run_results = RunResults(config=config)

    # Setup backtest clock
    self.clock = BacktestClock(start_time, end_time, ReplaySpeed.FAST)

    # Initialize strategies
    ctx = StrategyContext(
        mode='backtest',
        config=self.config,
        portfolio_state={}
    )

    for strategy in strategies:
        strategy.on_start(ctx)

    # Main execution loop
    self.start_time = datetime.now()

    try:
        while not self.clock.is_finished():
            current_time = self.clock.tick()

            # Get market data for current time
            market_data = self._get_market_data_at_time(symbols, current_time)

            if market_data:
                # Process each symbol's data
                for symbol in symbols:
                    if symbol.symbol in market_data:
                        # Create bar from market data
                        bar = self._create_bar_from_data(
                            symbol, market_data[symbol.symbol], current_time
                        )

                        if bar:
                            # Process bar for each strategy
                            for strategy in strategies:
                                signals = strategy.on_bar(bar)
                                self.run_results.signals.extend(signals)

                                # Process signals into orders
                                for signal in signals:
                                    order = self._process_signal(signal)
                                    if order:
                                        self.run_results.orders.append(order)

                                        # Simulate execution
                                        fill = self._simulate_execution(order, market_data)
                                        if fill:
                                            self.run_results.fills.append(fill)
                                            self.portfolio.process_fill(fill)

            # Update portfolio metrics
            self._update_portfolio_metrics()

            # Check risk limits
            if not self.risk_manager.check_portfolio_risk(self.portfolio):
                print("Risk limits violated, stopping backtest")
                break

        # Calculate final metrics
        self._calculate_performance_metrics()

    except Exception as e:
        print(f"Backtest execution error: {e}")
        import traceback
        traceback.print_exc()

    finally:
        # Cleanup strategies
        for strategy in strategies:
            strategy.on_stop(ctx)

        # Finalize results
        self.run_results.execution_time = (
            datetime.now() - self.start_time
        ).total_seconds()
        self.run_results.completed_at = Timestamp(datetime.now())

        # Save results
        self._save_results()

    return self.run_results

    def run_paper_trading(
    self,
    symbols: List[TradingSymbol],
    duration_hours: int = 8
) -> RunResults:
            """Run paper trading simulation."""
    # Create run configuration
    config = RunConfig(
        run_id=f"paper_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
        mode=EngineMode.PAPER,
        symbols=symbols,
        start_time=Timestamp(datetime.now()),
        end_time=Timestamp(datetime.now() + timedelta(hours=duration_hours)),
        strategies=[{'name': s.__class__.__name__} for s in self.strategies],
        data_config=self.config.get('data_config', {}),
        risk_config=self.config.get('risk_config', {}),
        execution_config=self.config.get('execution_config', {}),
        snapshot_id="live_data",  # No snapshot for live data
        config_hash=self._calculate_config_hash()
    )

    self.run_results = RunResults(config=config)

    # Initialize strategies
    ctx = StrategyContext(
        mode='paper',
        config=self.config,
        portfolio_state={}
    )

    for strategy in self.strategies:
        strategy.on_start(ctx)

    # Paper trading would integrate with broker simulation
    # For now, return placeholder results
    self.run_results.completed_at = Timestamp(datetime.now())
    return self.run_results

    def run_live_trading(
    self,
    symbols: List[TradingSymbol]
) -> RunResults:
            """Run live trading."""
    # Create run configuration
    config = RunConfig(
        run_id=f"live_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
        mode=EngineMode.LIVE,
        symbols=symbols,
        start_time=Timestamp(datetime.now()),
        end_time=Timestamp(datetime.now() + timedelta(hours=6.5)),  # Market hours
        strategies=[{'name': s.__class__.__name__} for s in self.strategies],
        data_config=self.config.get('data_config', {}),
        risk_config=self.config.get('risk_config', {}),
        execution_config=self.config.get('execution_config', {}),
        snapshot_id="live_data",
        config_hash=self._calculate_config_hash()
    )

    self.run_results = RunResults(config=config)

    # Initialize strategies
    ctx = StrategyContext(
        mode='live',
        config=self.config,
        portfolio_state={}
    )

    for strategy in self.strategies:
        strategy.on_start(ctx)

    # Live trading would integrate with real broker
    # For now, return placeholder results
    self.run_results.completed_at = Timestamp(datetime.now())
    return self.run_results

    def _process_signal(self, signal: Signal) -> Optional[Order]:
            """Process signal into order."""
    # Check risk limits
    if not self.portfolio.check_order_risk(signal):
        return None

    # Calculate position size
    market_data = {}  # Would get current market data
    quantity = self.portfolio.calculate_position_size(signal, market_data)

    # Create order
    order = Order(
        client_order_id=f"order_{len(self.run_results.orders)}",
        symbol=signal.symbol,
        order_type=OrderType.MARKET,  # Default to market order
        quantity=quantity,
        side='BUY' if signal.signal_type == SignalType.BUY else 'SELL',
        time_in_force=TimeInForce.DAY,
        strategy_id=signal.strategy_id
    )

    return order

    def _simulate_execution(
    self,
    order: Order,
    market_data: Dict[str, Dict[str, Any]]
) -> Optional[Fill]:
            """Simulate order execution."""
    # This would use FillSimulator
    # For now, return None
    return None

