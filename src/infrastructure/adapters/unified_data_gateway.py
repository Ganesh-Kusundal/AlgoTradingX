from src.infrastructure.dependency_injection.container import container
from src.domain.interfaces.data_gateway_interface import IDataGateway
from src.domain.interfaces.portfolio_manager_interface import IPortfolioManager
from src.domain.interfaces.strategy_executor_interface import IStrategyExecutor
from src.domain.interfaces.risk_manager_interface import IRiskManager
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Unified data gateway for historical and live market data."""

import abc
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional, Iterator, Union, Callable
from datetime import datetime, timedelta
from dataclasses import dataclass, field
from enum import Enum

# Domain imports
from src.domain.value_objects import TradingSymbol, Timestamp, Price, Quantity
from src.config.constants import TradingConstants


class DataMode(str, Enum):
    """Data access modes."""
    HISTORICAL = "historical"
    LIVE = "live"
    STREAMING = "streaming"


class Timeframe(str, Enum):
    """Standard timeframes."""
    TICK = "tick"
    M1 = "1m"
    M5 = "5m"
    M15 = "15m"
    M30 = "30m"
    H1 = "1h"
    H4 = "4h"
    D1 = "1d"
    W1 = "1w"
    MN1 = "1M"


@dataclass(frozen=True)
class DataSubscription:
    """Data subscription specification."""
    symbols: List[TradingSymbol]
    timeframe: Timeframe
    mode: DataMode
    start_time: Optional[Timestamp] = None
    end_time: Optional[Timestamp] = None
    callback: Optional[Callable] = None  # For live data


@dataclass(frozen=True)
class MarketDataPoint:
    """Unified market data point."""
    symbol: TradingSymbol
    timestamp: Timestamp
    price: Price
    volume: Quantity
    data_type: str = "tick"  # "tick", "bar", "quote"

    # Optional fields for different data types
    bid_price: Optional[Price] = None
    ask_price: Optional[Price] = None
    bid_size: Optional[Quantity] = None
    ask_size: Optional[Quantity] = None

    # Bar-specific fields
    open: Optional[Price] = None
    high: Optional[Price] = None
    low: Optional[Price] = None
    close: Optional[Price] = None

    def is_tick(self) -> bool:
        """Check if this is tick data."""
        return self.data_type == "tick"

    def is_bar(self) -> bool:
        """Check if this is bar data."""
        return self.data_type == "bar"

    def is_quote(self) -> bool:
        """Check if this is quote data."""
        return self.data_type == "quote"


class BarBuilder:
    """Unified bar building for historical and live data."""

    def __init__(self, timeframe: Timeframe):
        self.timeframe = timeframe
        self._bars: Dict[str, Dict] = {}
        self._current_bar: Dict[str, Any] = {}

    def process_tick(self, tick: MarketDataPoint) -> Optional[MarketDataPoint]:
        """Process tick and return completed bar if timeframe elapsed."""
        symbol = tick.symbol.symbol
        tick_time = tick.timestamp.to_datetime()

        # Calculate bar start time based on timeframe
        bar_start = self._get_bar_start_time(tick_time)

        # Initialize or update current bar
        if symbol not in self._bars or self._bars[symbol]['start_time'] != bar_start:
            # Complete previous bar if exists
            if symbol in self._bars:
                completed_bar = self._create_bar(symbol)
                if completed_bar:
                    # Reset for new bar
                    self._bars[symbol] = {
                        'start_time': bar_start,
                        'open': tick.price,
                        'high': tick.price,
                        'low': tick.price,
                        'close': tick.price,
                        'volume': tick.volume,
                        'tick_count': 1
                    }
                    return completed_bar

            # Initialize new bar
            self._bars[symbol] = {
                'start_time': bar_start,
                'open': tick.price,
                'high': tick.price,
                'low': tick.price,
                'close': tick.price,
                'volume': tick.volume,
                'tick_count': 1
            }
        else:
            # Update existing bar
            bar = self._bars[symbol]
            bar['high'] = max(bar['high'], tick.price)
            bar['low'] = min(bar['low'], tick.price)
            bar['close'] = tick.price
            bar['volume'] = Quantity(bar['volume'].value + tick.volume.value)
            bar['tick_count'] += 1

        return None

    def _get_bar_start_time(self, tick_time: datetime) -> datetime:
        """Calculate bar start time based on timeframe."""
        timeframe_minutes = {
    Timeframe.M1: 1,
    Timeframe.M5: 5,
    Timeframe.M15: 15,
    Timeframe.M30: 30,
    Timeframe.H1: 60,
    Timeframe.H4: 240,
    Timeframe.D1: 1440,
        }

        minutes = timeframe_minutes.get(self.timeframe, 1)

        # Round down to nearest timeframe boundary
        bar_time = tick_time.replace(second=0, microsecond=0)
        minutes_to_subtract = bar_time.minute % minutes
        bar_time = bar_time - timedelta(minutes=minutes_to_subtract)

        return bar_time

    def _create_bar(self, symbol: str) -> Optional[MarketDataPoint]:
        """Create completed bar from current bar data."""
        if symbol not in self._bars:
            return None

        bar_data = self._bars[symbol]
        if bar_data['tick_count'] == 0:
            return None

        return MarketDataPoint(
            symbol=TradingSymbol(symbol),
            timestamp=Timestamp(bar_data['start_time']),
            price=bar_data['close'],
            volume=bar_data['volume'],
            data_type="bar",
            open=bar_data['open'],
            high=bar_data['high'],
            low=bar_data['low'],
            close=bar_data['close']
        )

    def force_complete_bar(self, symbol: str) -> Optional[MarketDataPoint]:
        """Force completion of current bar."""
        return self._create_bar(symbol)


class DataGateway(ABC):
    """Unified interface for market data access."""

    def __init__(self):
        self._subscriptions: List[DataSubscription] = []
        self._bar_builders: Dict[str, BarBuilder] = {}
        self._clock = None  # For deterministic time in backtest

    @abstractmethod
    def subscribe(self, subscription: DataSubscription) -> None:
        """Subscribe to market data."""
        pass

    @abstractmethod
    def unsubscribe(self, subscription_id: str) -> None:
        """Unsubscribe from market data."""
        pass

    @abstractmethod
    def get_historical_data(
        self,
        symbols: List[TradingSymbol],
        start_time: Timestamp,
        end_time: Timestamp,
        timeframe: Timeframe = Timeframe.M1
    ) -> Dict[TradingSymbol, List[MarketDataPoint]]:
        """Get historical market data."""
        pass

    def get_data(self, mode: DataMode = DataMode.HISTORICAL) -> Iterator[MarketDataPoint]:
        """Get data stream based on mode."""
        if mode == DataMode.HISTORICAL:
            return self._get_historical_stream()
        elif mode == DataMode.LIVE:
            return self._get_live_stream()
        else:
            raise ValueError(f"Unsupported data mode: {mode}")

    @abstractmethod
    def _get_historical_stream(self) -> Iterator[MarketDataPoint]:
        """Get historical data as stream."""
        pass

    @abstractmethod
    def _get_live_stream(self) -> Iterator[MarketDataPoint]:
        """Get live data stream."""
        pass

    def set_clock(self, clock_func: Callable[[], Timestamp]) -> None:
        """Set clock function for deterministic time."""
        self._clock = clock_func

    def get_current_time(self) -> Timestamp:
        """Get current time from clock."""
        if self._clock:
            return self._clock()
        return Timestamp(datetime.now())


class DuckDBDataGateway(IDataGateway):
    """DuckDB implementation of DataGateway."""

    def __init__(self, database_path: str = "data/trading.db"):
        super().__init__()
        self.database_path = database_path
        self._connection = None
        self._initialize_connection()

    def _initialize_connection(self):
        """Initialize DuckDB connection."""
        import duckdb

        self._connection = duckdb.connect(self.database_path)

        # Install extensions
        self._connection.execute("INSTALL parquet;")
        self._connection.execute("LOAD parquet;")

    def subscribe(self, subscription: DataSubscription) -> None:
        """Subscribe to data."""
        self._subscriptions.append(subscription)

        # Initialize bar builder for timeframe subscriptions
        if subscription.timeframe != Timeframe.TICK:
            for symbol in subscription.symbols:
                key = f"{symbol.symbol}_{subscription.timeframe}"
                if key not in self._bar_builders:
                    self._bar_builders[key] = BarBuilder(subscription.timeframe)

    def unsubscribe(self, subscription_id: str) -> None:
        """Unsubscribe from data."""
        self._subscriptions = [
            sub for sub in self._subscriptions
            if sub.callback.__name__ != subscription_id
        ]

    def get_historical_data(
        self,
        symbols: List[TradingSymbol],
        start_time: Timestamp,
        end_time: Timestamp,
        timeframe: Timeframe = Timeframe.M1
    ) -> Dict[TradingSymbol, List[MarketDataPoint]]:
        """Get historical data from DuckDB."""
        if not self._connection:
            return {}

        results = {}

        for symbol in symbols:
            try:
                query = f"""
    SELECT symbol, timestamp, open, high, low, close, volume
    FROM "{symbol.symbol}"
    WHERE timestamp >= ?
    AND timestamp <= ?
    ORDER BY timestamp
                """

                df = self._connection.execute(
                    query,
                    (start_time.to_datetime(), end_time.to_datetime())
                ).fetchdf()

                bars = []
                for _, row in df.iterrows():
                    bar = MarketDataPoint(
                        symbol=symbol,
                        timestamp=Timestamp(row['timestamp']),
                        price=Price(row['close']),
                        volume=Quantity(int(row['volume'])),
                        data_type="bar",
                        open=Price(row['open']),
                        high=Price(row['high']),
                        low=Price(row['low']),
                        close=Price(row['close'])
                    )
                    bars.append(bar)

                results[symbol] = bars

            except Exception as e:
                print(f"Error fetching data for {symbol}: {e}")
                results[symbol] = []

        return results

    def _get_historical_stream(self) -> Iterator[MarketDataPoint]:
        """Stream historical data."""
        # Get all active historical subscriptions
        historical_subs = [
            sub for sub in self._subscriptions
            if sub.mode == DataMode.HISTORICAL
        ]

        for subscription in historical_subs:
            for symbol in subscription.symbols:
                data = self.get_historical_data([symbol], subscription.start_time, subscription.end_time, subscription.timeframe)
                for point in data[symbol]:
                    yield point

    def _get_live_stream(self) -> Iterator[MarketDataPoint]:
        """Stream live data."""
        # This would integrate with real-time data sources
        # For now, return empty iterator
        return iter([])


class UnifiedEngine:
    """Engine that uses unified data gateway."""

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.data_gateway = container.get(IDataGateway)
        self._strategies = []
        self._running = False

    def add_strategy(self, strategy) -> None:
        """Add strategy to engine."""
        self._strategies.append(strategy)

    def run_backtest(
        self,
        symbols: List[TradingSymbol],
        start_time: Timestamp,
        end_time: Timestamp,
        strategies: List[Any]
    ) -> Dict[str, Any]:
        """Run unified backtest."""

        # Subscribe to historical data
        subscription = DataSubscription(
    symbols=symbols,
    timeframe=Timeframe.M1,
    mode=DataMode.HISTORICAL,
    start_time=start_time,
    end_time=end_time
        )
        self.data_gateway.subscribe(subscription)

        # Initialize strategies
        ctx = {'mode': 'backtest', 'config': self.config, 'symbols': symbols}
        for strategy in strategies:
            strategy.on_start(ctx)

        results = {
            'signals': [],
            'orders': [],
            'fills': [],
            'portfolio_history': []
        }

        # Process data stream
        for data_point in self.data_gateway.get_data(DataMode.HISTORICAL):
            if data_point.is_bar():
                # Process bar for each strategy
                for strategy in strategies:
                    signals = strategy.on_bar(data_point)
                    results['signals'].extend(signals)

        # Convert signals to orders (simplified)
        for signal in signals:
            if signal.signal_type in ['BUY', 'SELL']:
                order = self._create_order_from_signal(signal)
                results['orders'].append(order)

        # Cleanup
        for strategy in strategies:
            strategy.on_stop(ctx)

        return results

    def _create_order_from_signal(self, signal) -> Dict[str, Any]:
        """Create order from signal."""
        return {
    'symbol': signal.symbol,
    'side': signal.signal_type,
    'quantity': 100,  # Simplified
    'timestamp': signal.timestamp,
    'signal_strength': signal.strength
        }


# Example usage
if __name__ == "__main__":
    from src.infrastructure.adapters.unified_strategy_interface import create_ma_crossover_strategy
    from src.domain.value_objects import TradingSymbol, Timestamp
    from datetime import datetime

    # Create engine
    engine = UnifiedEngine({'mode': 'backtest'})

    # Create strategy
    strategy = create_ma_crossover_strategy()

    # Add strategy
    engine.add_strategy(strategy)

    # Define symbols and time range
    symbols = [TradingSymbol(symbol="AXISBANK")]
    start_time = Timestamp(datetime(2024, 1, 1))
    end_time = Timestamp(datetime(2024, 1, 2))

    # Run backtest
    results = engine.run_backtest(symbols, start_time, end_time, [strategy])

    print(f"Backtest completed with {len(results['signals'])} signals")
    print(f"Generated {len(results['orders'])} orders")
