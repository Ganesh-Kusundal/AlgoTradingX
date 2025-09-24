from src.infrastructure.dependency_injection.container import container
from src.domain.interfaces.data_gateway_interface import IDataGateway
from src.domain.interfaces.portfolio_manager_interface import IPortfolioManager
from src.domain.interfaces.strategy_executor_interface import IStrategyExecutor
from src.domain.interfaces.risk_manager_interface import IRiskManager
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Complete unified engine for backtest ↔ paper ↔ live with deterministic snapshots."""
from .datamanager import DataManager
from .strategyexecutor import StrategyExecutor
from .portfoliomanager import PortfolioManager
from .performancetracker import PerformanceTracker
from .configurationmanager import ConfigurationManager

import abc
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional, Iterator, Union, Callable
from dataclasses import dataclass, field
from datetime import datetime, timedelta
import hashlib
import json
import os
from pathlib import Path

# Domain imports
from src.domain.value_objects import TradingSymbol, Timestamp, Price, Quantity
from src.config.constants import TradingConstants
from src.domain.exceptions import TradingSystemError

# Import new components
from src.infrastructure.adapters.unified_strategy_interface import (
    BaseStrategy, StrategyContext, Signal, Bar, Tick, Order,
    SignalType, OrderType, TimeInForce
)
from src.infrastructure.adapters.unified_data_gateway import (
    DataGateway, DuckDBDataGateway, BarBuilder, MarketDataPoint,
    Timeframe, DataMode, DataSubscription
)
from src.domain.services.risk.cost_slippage_modeling import (
    SlippageModel, CostModel, FillSimulator, MicrostructureModel
)
from src.domain.entities.trading.order_state_machine import (
    OrderStateMachine, CommandDeduplicator, OrderValidator,
    OrderCommand, Order, Fill
)
from src.domain.entities.portfolio.production_portfolio import Portfolio, RiskManager, PositionSizer


class EngineMode(str, Enum):
    """Engine execution modes."""
    BACKTEST = "backtest"
    PAPER = "paper"
    LIVE = "live"


class ReplaySpeed(str, Enum):
    """Backtest replay speeds."""
    REAL_TIME = "real_time"  # 1x speed
    FAST = "fast"  # As fast as possible
    SLOW = "slow"  # Slower than real time for debugging


@dataclass(frozen=True)
class RunConfig:
    """Immutable run configuration for deterministic execution."""
    run_id: str
    mode: EngineMode
    symbols: List[TradingSymbol]
    start_time: Timestamp
    end_time: Timestamp
    strategies: List[Dict[str, Any]]
    data_config: Dict[str, Any]
    risk_config: Dict[str, Any]
    execution_config: Dict[str, Any]
    snapshot_id: str  # Hash of data snapshot
    config_hash: str  # Hash of configuration
    random_seed: int = 42

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            'run_id': self.run_id,
            'mode': self.mode,
            'symbols': [s.symbol for s in self.symbols],
            'start_time': self.start_time.to_datetime().isoformat(),
            'end_time': self.end_time.to_datetime().isoformat(),
            'strategies': self.strategies,
            'data_config': self.data_config,
            'risk_config': self.risk_config,
            'execution_config': self.execution_config,
            'snapshot_id': self.snapshot_id,
            'config_hash': self.config_hash,
            'random_seed': self.random_seed
        }


@dataclass
class RunResults:
    """Results from engine execution."""
    config: RunConfig
    signals: List[Signal] = field(default_factory=list)
    orders: List[Order] = field(default_factory=list)
    fills: List[Fill] = field(default_factory=list)
    portfolio_history: List[Dict[str, Any]] = field(default_factory=list)
    risk_violations: List[Dict[str, Any]] = field(default_factory=list)
    performance_metrics: Dict[str, Any] = field(default_factory=dict)
    execution_time: float = 0.0
    completed_at: Optional[Timestamp] = None


class DeterministicSnapshot:
    """Manages deterministic data snapshots for reproducible backtests."""

    def __init__(self, data_dir: str = "data/snapshots"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)

    def create_snapshot(
        self,
        symbols: List[TradingSymbol],
        start_time: Timestamp,
        end_time: Timestamp,
        data_gateway: DataGateway
    ) -> str:
        """Create deterministic snapshot of market data."""
        # Get data for snapshot
        snapshot_data = {}
        for symbol in symbols:
            data = data_gateway.get_historical_data([symbol], start_time, end_time)
            if data:
                snapshot_data[symbol.symbol] = [
                    {
                        'timestamp': point.timestamp.to_datetime().isoformat(),
                        'price': float(point.price.value),
                        'volume': point.volume.value,
                        'data_type': point.data_type
                    }
                    for point in data[symbol]
                ]

        # Create snapshot ID (hash of data)
        snapshot_content = json.dumps(snapshot_data, sort_keys=True)
        snapshot_id = hashlib.sha256(snapshot_content.encode()).hexdigest()[:16]

        # Save snapshot
        snapshot_file = self.data_dir / f"snapshot_{snapshot_id}.json"
        with open(snapshot_file, 'w') as f:
            json.dump({
                'snapshot_id': snapshot_id,
                'symbols': [s.symbol for s in symbols],
                'start_time': start_time.to_datetime().isoformat(),
                'end_time': end_time.to_datetime().isoformat(),
                'data': snapshot_data
            }, f, indent=2)

        return snapshot_id

    def load_snapshot(self, snapshot_id: str) -> Dict[str, Any]:
        """Load snapshot by ID."""
        snapshot_file = self.data_dir / f"snapshot_{snapshot_id}.json"
        if not snapshot_file.exists():
            raise FileNotFoundError(f"Snapshot {snapshot_id} not found")

        with open(snapshot_file, 'r') as f:
            return json.load(f)

    def list_snapshots(self) -> List[Dict[str, Any]]:
        """List all available snapshots."""
        snapshots = []
        for snapshot_file in self.data_dir.glob("snapshot_*.json"):
            with open(snapshot_file, 'r') as f:
                snapshot_data = json.load(f)
                snapshots.append({
                    'snapshot_id': snapshot_data['snapshot_id'],
                    'symbols': snapshot_data['symbols'],
                    'start_time': snapshot_data['start_time'],
                    'end_time': snapshot_data['end_time'],
                    'file_path': str(snapshot_file)
                })
        return snapshots


class BacktestClock:
    """Deterministic clock for backtesting."""

    def __init__(self, start_time: Timestamp, end_time: Timestamp, speed: ReplaySpeed):
        self.current_time = start_time
        self.start_time = start_time
        self.end_time = end_time
        self.speed = speed
        self.paused = False
        self._time_multiplier = self._get_time_multiplier()

    def _get_time_multiplier(self) -> float:
        """Get time multiplier based on speed."""
        multipliers = {
            ReplaySpeed.REAL_TIME: 1.0,
            ReplaySpeed.FAST: 1000.0,  # 1000x faster
            ReplaySpeed.SLOW: 0.1,     # 10x slower
        }
        return multipliers.get(self.speed, 1.0)

    def tick(self, delta: timedelta = timedelta(milliseconds=1000)) -> Timestamp:
        """Advance clock by delta."""
        if self.paused:
            return self.current_time

        # Scale delta by time multiplier
        scaled_delta = timedelta(
            seconds=float(delta.total_seconds()) * self._time_multiplier
        )

        self.current_time = Timestamp(
            self.current_time.to_datetime() + scaled_delta
        )

        return self.current_time

    def is_finished(self) -> bool:
        """Check if backtest is finished."""
        return self.current_time.to_datetime() >= self.end_time.to_datetime()

    def reset(self) -> None:
        """Reset clock to start time."""
        self.current_time = self.start_time


class UnifiedEngine:
    """Complete unified engine for all trading modes."""

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.mode = EngineMode(config.get('mode', 'backtest'))

        # Initialize components
        self.data_gateway = self._create_data_gateway()
        self.order_machine = container.get(IStrategyExecutor))
        self.portfolio = self._create_portfolio()
        self.risk_manager = self.portfolio.risk_manager
        self.strategies: List[BaseStrategy] = []

        # Backtest-specific components
        self.snapshot_manager = DeterministicSnapshot()
        self.clock = None
        self.run_results: Optional[RunResults] = None

        # Performance tracking
        self.start_time = None
        self.metrics = {}

    def _create_data_gateway(self) -> DataGateway:
        """Create appropriate data gateway for mode."""
        if self.mode == EngineMode.BACKTEST:
            return container.get(IDataGateway)self.config.get('database_path', 'data/trading.db'))
        else:
            # Would integrate with live data sources
            return container.get(IDataGateway))

    def _create_portfolio(self) -> Portfolio:
        """Create portfolio with risk management."""
        initial_cash = self.config.get('initial_cash', 1000000)
        return container.get(IPortfolioManager)initial_cash, self.config)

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

    def _get_market_data_at_time(
        self,
        symbols: List[TradingSymbol],
        timestamp: Timestamp
    ) -> Dict[str, Dict[str, Any]]:
        """Get market data at specific timestamp."""
        # This would query the data gateway for data at timestamp
        # For now, return placeholder
        return {}

    def _create_bar_from_data(
        self,
        symbol: TradingSymbol,
        data: Dict[str, Any],
        timestamp: Timestamp
    ) -> Optional[Bar]:
        """Create Bar from market data."""
        # For now, return None - would need actual data
        return None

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

    def _update_portfolio_metrics(self) -> None:
        """Update portfolio metrics."""
        if self.run_results:
            self.run_results.portfolio_history.append({
                'timestamp': datetime.now().isoformat(),
                'total_value': float(self.portfolio.total_value.amount),
                'cash': float(self.portfolio.cash.amount),
                'positions_count': len(self.portfolio.positions)
            })

    def _calculate_performance_metrics(self) -> None:
        """Calculate performance metrics."""
        if not self.run_results:
            return

        # Calculate basic metrics
        total_return = (
            float(self.portfolio.total_value.amount) -
            float(self.portfolio.initial_cash.amount)
        ) / float(self.portfolio.initial_cash.amount)

        self.run_results.performance_metrics = {
            'total_return': total_return,
            'total_value': float(self.portfolio.total_value.amount),
            'total_trades': len(self.portfolio.trades),
            'winning_trades': len([t for t in self.portfolio.trades if t.price.value > 0]),  # Simplified
            'losing_trades': len([t for t in self.portfolio.trades if t.price.value <= 0]),  # Simplified
            'max_drawdown': float(self.portfolio.max_drawdown.amount),
            'sharpe_ratio': 0.0,  # Would need calculation
            'win_rate': 0.5  # Simplified
        }

    def _calculate_config_hash(self) -> str:
        """Calculate hash of current configuration."""
        config_str = json.dumps(self.config, sort_keys=True)
        return hashlib.sha256(config_str.encode()).hexdigest()[:16]

    def _save_results(self) -> None:
        """Save run results to disk."""
        if not self.run_results:
            return

        # Create results directory
        results_dir = Path("data/runs") / self.run_results.config.run_id
        results_dir.mkdir(parents=True, exist_ok=True)

        # Save configuration
        config_file = results_dir / "config.json"
        with open(config_file, 'w') as f:
            json.dump(self.run_results.config.to_dict(), f, indent=2)

        # Save results
        results_file = results_dir / "results.json"
        with open(results_file, 'w') as f:
            json.dump({
                'signals_count': len(self.run_results.signals),
                'orders_count': len(self.run_results.orders),
                'fills_count': len(self.run_results.fills),
                'portfolio_history_count': len(self.run_results.portfolio_history),
                'performance_metrics': self.run_results.performance_metrics,
                'execution_time': self.run_results.execution_time
            }, f, indent=2)

        print(f"Results saved to {results_dir}")


# Example usage
if __name__ == "__main__":
    from src.domain.value_objects import TradingSymbol, Timestamp, Money
    from datetime import datetime
    from decimal import Decimal

    # Create engine
    config = {
        'mode': 'backtest',
        'initial_cash': Money(Decimal('1000000'), "INR"),
        'database_path': 'data/trading.db',
        'risk_config': {
            'max_daily_loss_absolute': Money(50000, "INR"),
            'max_position_size_percentage': 0.25,
            'max_leverage': 2.0
        },
        'sizing_config': {
            'method': 'fixed_fractional',
            'base_fraction': 0.02
        }
    }

    engine = UnifiedEngine(config)

    # Add strategy
    from src.infrastructure.adapters.unified_strategy_interface import create_ma_crossover_strategy
    strategy = create_ma_crossover_strategy()
    engine.add_strategy(strategy)

    # Define test parameters
    symbols = [TradingSymbol('TEST')]
    start_time = Timestamp(datetime(2024, 1, 1))
    end_time = Timestamp(datetime(2024, 1, 2))

    # Run backtest
    print("Running backtest...")
    results = engine.run_backtest(symbols, start_time, end_time, [strategy])

    print("Backtest completed!")
    print(f"Generated {len(results.signals)} signals")
    print(f"Generated {len(results.orders)} orders")
    print(f"Generated {len(results.fills)} fills")
    print(f"Final portfolio value: {results.performance_metrics.get('total_value', 0)}")
    print(f"Total return: {results.performance_metrics.get('total_return', 0):.2%}")
