#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Production-ready strategy interface for backtest ↔ paper ↔ live parity."""

import abc
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional, Protocol, NamedTuple, Union
from datetime import datetime
from dataclasses import dataclass, field
from enum import Enum

# Domain imports
from src.domain.value_objects import TradingSymbol, Timestamp, Price
from src.domain.value_objects import Quantity, Money, Percentage
from src.config.constants import TradingConstants


class SignalType(str, Enum):
    """Trading signal types."""
    BUY = "BUY"
    SELL = "SELL"
    HOLD = "HOLD"


class OrderType(str, Enum):
    """Order types."""
    MARKET = "MARKET"
    LIMIT = "LIMIT"
    STOP = "STOP"
    STOP_LIMIT = "STOP_LIMIT"


class TimeInForce(str, Enum):
    """Time-in-force instructions."""
    DAY = "DAY"
    GTC = "GTC"
    IOC = "IOC"
    FOK = "FOK"


@dataclass(frozen=True)
class Signal:
    """Production-ready trading signal."""
    symbol: TradingSymbol
    signal_type: SignalType
    strength: float  # 0.0 to 1.0 confidence level
    price: Optional[Price] = None
    timestamp: Optional[Timestamp] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    strategy_id: str = ""

    def __post_init__(self):
        """Validate signal constraints."""
        if not 0.0 <= self.strength <= 1.0:
            raise ValueError("Signal strength must be between 0.0 and 1.0")

        if self.signal_type not in [SignalType.BUY, SignalType.SELL, SignalType.HOLD]:
            raise ValueError("Invalid signal type")


@dataclass(frozen=True)
class Bar:
    """OHLCV bar with metadata."""
    symbol: TradingSymbol
    timestamp: Timestamp
    open: Price
    high: Price
    low: Price
    close: Price
    volume: Quantity
    timeframe: str = "1m"

    def is_complete(self) -> bool:
        """Check if bar is complete (has volume)."""
        return self.volume.value > 0

    def range(self) -> float:
        """Calculate high-low range."""
        return float((self.high - self.low).value)

    def body_size(self) -> float:
        """Calculate open-close range."""
        return float((self.close - self.open).value)


@dataclass(frozen=True)
class Tick:
    """Market tick data."""
    symbol: TradingSymbol
    timestamp: Timestamp
    price: Price
    size: Quantity
    side: str  # "BUY" or "SELL"
    exchange: str = "NSE"


@dataclass(frozen=True)
class Order:
    """Production-ready order with full specification."""
    symbol: TradingSymbol
    order_type: OrderType
    quantity: Quantity
    side: str  # "BUY" or "SELL"
    price: Optional[Price] = None  # For limit orders
    stop_price: Optional[Price] = None  # For stop orders
    time_in_force: TimeInForce = TimeInForce.DAY
    client_order_id: str = ""  # Strategy-generated ID
    metadata: Dict[str, Any] = field(default_factory=dict)

    def is_market_order(self) -> bool:
        return self.order_type == OrderType.MARKET

    def is_limit_order(self) -> bool:
        return self.order_type == OrderType.LIMIT

    def is_stop_order(self) -> bool:
        return self.order_type in [OrderType.STOP, OrderType.STOP_LIMIT]

    def requires_price(self) -> bool:
        """Check if order requires a price parameter."""
        return self.order_type in [OrderType.LIMIT, OrderType.STOP_LIMIT]


class StrategyContext:
    """Context passed to strategies with immutable state."""

    def __init__(self, mode: str, config: Dict[str, Any], portfolio_state: Dict[str, Any]):
        self.mode = mode  # "backtest", "paper", "live"
        self.config = config
        self.portfolio_state = portfolio_state
        self.market_data = {}  # Symbol -> recent bars/ticks
        self.start_time = datetime.now()

    def get_market_data(self, symbol: TradingSymbol, lookback: int = 1) -> List[Union[Bar, Tick]]:
        """Get recent market data for a symbol."""
        return self.market_data.get(symbol.symbol, [])[-lookback:]

    def is_backtest(self) -> bool:
        return self.mode == "backtest"

    def is_paper_trading(self) -> bool:
        return self.mode == "paper"

    def is_live_trading(self) -> bool:
        return self.mode == "live"


class StrategyProtocol(Protocol):
    """Protocol defining the strategy interface for parity."""

    def on_start(self, ctx: StrategyContext) -> None:
        """Called when strategy starts."""
        ...

    def on_bar(self, bar: Bar) -> List[Signal]:
        """Called for each bar in backtest/live."""
        ...

    def on_tick(self, tick: Tick) -> List[Signal]:
        """Called for each tick in live mode."""
        ...

    def on_event(self, event: Any) -> None:
        """Called for system events (order fills, etc.)."""
        ...

    def on_stop(self, ctx: StrategyContext) -> None:
        """Called when strategy stops."""
        ...


class BaseStrategy(ABC):
    """Base implementation of strategy protocol."""

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.strategy_id = config.get('strategy_id', 'unknown')
        self.parameters = config.get('parameters', {})
        self._state: Dict[str, Any] = {}
        self._warmup_complete = False

    @abstractmethod
    def on_start(self, ctx: StrategyContext) -> None:
        """Initialize strategy state."""
        pass

    @abstractmethod
    def on_bar(self, bar: Bar) -> List[Signal]:
        """Process bar data and generate signals."""
        pass

    def on_tick(self, tick: Tick) -> List[Signal]:
        """Default tick handler (can be overridden)."""
        # Default: aggregate ticks into bars and call on_bar
        return []

    def on_event(self, event: Any) -> None:
        """Handle system events (fills, etc.)."""
        # Default: no-op
        pass

    @abstractmethod
    def on_stop(self, ctx: StrategyContext) -> None:
        """Cleanup strategy state."""
        pass

    def get_state(self) -> Dict[str, Any]:
        """Get serializable strategy state."""
        return {
            'strategy_id': self.strategy_id,
            'parameters': self.parameters,
            'state': self._state,
            'warmup_complete': self._warmup_complete
        }

    def set_state(self, state: Dict[str, Any]) -> None:
        """Restore strategy state."""
        self.strategy_id = state.get('strategy_id', self.strategy_id)
        self.parameters = state.get('parameters', self.parameters)
        self._state = state.get('state', {})
        self._warmup_complete = state.get('warmup_complete', False)

    def is_warmup_complete(self) -> bool:
        """Check if strategy warmup is complete."""
        return self._warmup_complete

    def mark_warmup_complete(self) -> None:
        """Mark warmup as complete."""
        self._warmup_complete = True


class UnifiedEngine:
    """Unified engine interface for backtest/paper/live modes."""

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.mode = config.get('mode', 'backtest')  # backtest, paper, live
        self.strategies: List[BaseStrategy] = []
        self.data_gateway = None
        self.execution_handler = None
        self.portfolio = None

    def add_strategy(self, strategy: BaseStrategy) -> None:
        """Add strategy to engine."""
        self.strategies.append(strategy)

    def run(self) -> Dict[str, Any]:
        """Run the engine in the specified mode."""
        if self.mode == "backtest":
            return self._run_backtest()
        elif self.mode == "paper":
            return self._run_paper_trading()
        elif self.mode == "live":
            return self._run_live_trading()
        else:
            raise ValueError(f"Unknown mode: {self.mode}")

    def _run_backtest(self) -> Dict[str, Any]:
        """Run backtest mode."""
        results = {
            'mode': 'backtest',
            'orders': [],
            'fills': [],
            'signals': [],
            'portfolio_history': []
        }

        # Initialize strategies
        ctx = StrategyContext(mode='backtest', config=self.config, portfolio_state={})
        for strategy in self.strategies:
            strategy.on_start(ctx)

        # Process historical data
        for bar in self._get_historical_data():
            # Process bar for each strategy
            for strategy in self.strategies:
                signals = strategy.on_bar(bar)
                results['signals'].extend(signals)

                # Convert signals to orders
                for signal in signals:
                    order = self._signal_to_order(signal)
                    if order:
                        results['orders'].append(order)

                        # Simulate execution
                        fill = self._simulate_fill(order)
                        results['fills'].append(fill)

                        # Update portfolio
                        self._update_portfolio(fill)

            # Record portfolio state
            results['portfolio_history'].append(self._get_portfolio_state())

        # Cleanup
        for strategy in self.strategies:
            strategy.on_stop(ctx)

        return results

    def _run_paper_trading(self) -> Dict[str, Any]:
        """Run paper trading mode."""
        # Similar to backtest but with live data and broker simulation
        return self._run_backtest()  # Placeholder

    def _run_live_trading(self) -> Dict[str, Any]:
        """Run live trading mode."""
        # Real broker integration
        return self._run_backtest()  # Placeholder

    def _get_historical_data(self) -> List[Bar]:
        """Get historical data as unified Bar objects."""
        # Placeholder - would integrate with data gateway
        return []

    def _signal_to_order(self, signal: Signal) -> Optional[Order]:
        """Convert signal to order using portfolio sizing."""
        # Placeholder - would use portfolio sizing logic
        return None

    def _simulate_fill(self, order: Order) -> Any:
        """Simulate order fill."""
        # Placeholder - would use fill simulator
        return None

    def _update_portfolio(self, fill: Any) -> None:
        """Update portfolio with fill."""
        # Placeholder - would update portfolio state
        pass

    def _get_portfolio_state(self) -> Dict[str, Any]:
        """Get current portfolio state."""
        # Placeholder - would return portfolio snapshot
        return {}


# Example implementation of a simple strategy
class MACrossoverStrategy(BaseStrategy):
    """Moving Average Crossover Strategy - Blueprint compliant."""

    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.short_window = self.parameters.get('short_window', 20)
        self.long_window = self.parameters.get('long_window', 50)
        self.prices: Dict[str, List[float]] = {}

    def on_start(self, ctx: StrategyContext) -> None:
        """Initialize strategy."""
        print(f"Starting MA Crossover Strategy: {self.strategy_id}")

    def on_bar(self, bar: Bar) -> List[Signal]:
        """Process bar and generate signals."""
        signals = []

        # Update price history
        symbol = bar.symbol.symbol
        if symbol not in self.prices:
            self.prices[symbol] = []

        self.prices[symbol].append(float(bar.close.value))
        prices = self.prices[symbol]

        # Need enough data for indicators
        if len(prices) < self.long_window:
            return signals

        # Calculate moving averages
        short_ma = sum(prices[-self.short_window:]) / self.short_window
        long_ma = sum(prices[-self.long_window:]) / self.long_window

        # Generate signals
        if short_ma > long_ma and not self._is_long_position(symbol):
            # Buy signal
            signals.append(Signal(
                symbol=bar.symbol,
                signal_type=SignalType.BUY,
                strength=min((short_ma - long_ma) / long_ma, 1.0),
                timestamp=bar.timestamp,
                strategy_id=self.strategy_id,
                metadata={'short_ma': short_ma, 'long_ma': long_ma}
            ))
            self._state[f"{symbol}_position"] = "long"

        elif short_ma < long_ma and self._is_long_position(symbol):
            # Sell signal
            signals.append(Signal(
                symbol=bar.symbol,
                signal_type=SignalType.SELL,
                strength=min((long_ma - short_ma) / long_ma, 1.0),
                timestamp=bar.timestamp,
                strategy_id=self.strategy_id,
                metadata={'short_ma': short_ma, 'long_ma': long_ma}
            ))
            self._state[f"{symbol}_position"] = "flat"

        return signals

    def _is_long_position(self, symbol: str) -> bool:
        """Check if we have a long position in the symbol."""
        return self._state.get(f"{symbol}_position") == "long"

    def on_stop(self, ctx: StrategyContext) -> None:
        """Cleanup strategy."""
        print(f"Stopping MA Crossover Strategy: {self.strategy_id}")
        self.prices.clear()


# Factory functions for easy strategy creation
def create_ma_crossover_strategy(
    short_window: int = 20,
    long_window: int = 50,
    strategy_id: str = "ma_crossover"
) -> MACrossoverStrategy:
    """Create MA crossover strategy instance."""
    config = {
        'strategy_id': strategy_id,
        'parameters': {
            'short_window': short_window,
            'long_window': long_window
        }
    }
    return MACrossoverStrategy(config)


# Example usage and testing
if __name__ == "__main__":
    # Create strategy
    strategy = create_ma_crossover_strategy()

    # Create sample bar data
    symbol = TradingSymbol(symbol="TEST")
    bars = []

    # Generate sample price data with crossover
    base_price = 100.0
    for i in range(60):
        if i < 30:
            # Downtrend
            price = base_price - i * 0.5
        else:
            # Uptrend
            price = base_price - 30 * 0.5 + (i - 30) * 1.0

        bar = Bar(
            symbol=symbol,
            timestamp=Timestamp(datetime.now()),
            open=Price(price),
            high=Price(price * 1.01),
            low=Price(price * 0.99),
            close=Price(price),
            volume=Quantity(1000)
        )
        bars.append(bar)

    # Test strategy
    ctx = StrategyContext(mode='backtest', config={}, portfolio_state={})
    strategy.on_start(ctx)

    signals = []
    for bar in bars:
        bar_signals = strategy.on_bar(bar)
        signals.extend(bar_signals)

    print(f"Generated {len(signals)} signals")
    for signal in signals[:5]:  # Show first 5 signals
        print(f"Signal: {signal.signal_type} {signal.symbol} strength={signal.strength:.2f}")

    strategy.on_stop(ctx)
