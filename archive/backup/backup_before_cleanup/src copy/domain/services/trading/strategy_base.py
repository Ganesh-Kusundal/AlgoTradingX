from src.domain.interfaces.istrategyexecution import IStrategyExecution
from src.domain.interfaces.istrategyvalidation import IStrategyValidation
from src.domain.interfaces.istrategylifecycle import IStrategyLifecycle
from src.domain.interfaces.istrategyreporting import IStrategyReporting
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unified Strategy Interface - Single source of truth for all trading strategies.

This module provides the ONE TRUE strategy interface that all 26+ strategies must implement
to ensure production parity across backtest ↔ paper ↔ live modes.

CRITICAL: This replaces all 4 existing interfaces:
- Strategy (src/core/strategy.py) - DEPRECATED
- BaseStrategy (src/core/unified_strategy_interface.py) - MIGRATED HERE
- StrategyInterface (src/interfaces/strategy_interface.py) - DEPRECATED
- StrategyProtocol (src/core/unified_strategy_interface.py) - MIGRATED HERE
"""

import abc
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional, Protocol, Union
from datetime import datetime
from dataclasses import dataclass, field
from enum import Enum

# Domain imports
from src.domain.value_objects import TradingSymbol, Timestamp, Price, Quantity, Money


class SignalType(str, Enum):
    """Standardized trading signal types."""
    BUY = "BUY"
    SELL = "SELL" 
    HOLD = "HOLD"
    EXIT = "EXIT"  # For closing positions
    LONG = "LONG"  # Alias for BUY (legacy compatibility)
    SHORT = "SHORT"  # For short selling


@dataclass(frozen=True)
class Signal:
    """Production-ready trading signal with full validation."""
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
            raise ValueError(f"Signal strength must be between 0.0 and 1.0, got {self.strength}")
        
        if self.signal_type not in SignalType:
            raise ValueError(f"Invalid signal type: {self.signal_type}")


@dataclass(frozen=True)
class Bar:
    """OHLCV bar with metadata - standardized across all data sources."""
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

    def range_pct(self) -> float:
        """Calculate (high-low)/close percentage."""
        if self.close.value == 0:
            return 0.0
        return float((self.high.value - self.low.value) / self.close.value * 100)

    def body_pct(self) -> float:
        """Calculate (close-open)/close percentage."""
        if self.close.value == 0:
            return 0.0
        return float((self.close.value - self.open.value) / self.close.value * 100)


@dataclass(frozen=True)
class Tick:
    """Market tick data for live trading."""
    symbol: TradingSymbol
    timestamp: Timestamp
    price: Price
    size: Quantity
    side: str  # "BUY" or "SELL"
    exchange: str = "NSE"


class StrategyContext:
    """Context passed to strategies - encapsulates environment state."""

    def __init__(self, mode: str, config: Dict[str, Any], portfolio_state: Dict[str, Any]):
        """
        Initialize strategy context.
        
        Args:
            mode: "backtest", "paper", or "live"
            config: Strategy configuration parameters
            portfolio_state: Current portfolio state (positions, cash, etc.)
        """
        self.mode = mode
        self.config = config
        self.portfolio_state = portfolio_state
        self.market_data: Dict[str, List[Union[Bar, Tick]]] = {}
        self.start_time = datetime.now()

    def is_backtest(self) -> bool:
        """Check if running in backtest mode."""
        return self.mode == "backtest"

    def is_paper_trading(self) -> bool:
        """Check if running in paper trading mode."""
        return self.mode == "paper"

    def is_live_trading(self) -> bool:
        """Check if running in live trading mode."""
        return self.mode == "live"

    def get_current_cash(self) -> Money:
        """Get current cash balance."""
        from decimal import Decimal
        cash_value = self.portfolio_state.get('cash', 0.0)
        return Money(value=Decimal(str(cash_value)))

    def get_position(self, symbol: TradingSymbol) -> int:
        """Get current position for symbol (positive=long, negative=short, 0=no position)."""
        positions = self.portfolio_state.get('positions', {})
        symbol_str = symbol.value if hasattr(symbol, 'value') else str(symbol)
        return positions.get(symbol_str, 0)


class BaseStrategyProtocol(Protocol):
    """
    Protocol defining the strategy interface for type checking.
    All strategies MUST implement these methods.
    """

    def on_start(self, ctx: StrategyContext) -> None:
        """Called when strategy starts - initialize state here."""
        ...

    def on_bar(self, bar: Bar, ctx: StrategyContext) -> List[Signal]:
        """
        Called for each bar - MAIN STRATEGY LOGIC HERE.
        
        This method MUST behave identically across backtest/paper/live modes.
        """
        ...

    def on_tick(self, tick: Tick, ctx: StrategyContext) -> List[Signal]:
        """Called for each tick in live mode (optional)."""
        ...

    def on_stop(self, ctx: StrategyContext) -> None:
        """Called when strategy stops - cleanup here."""
        ...

    def get_parameters(self) -> Dict[str, Any]:
        """Get strategy parameters for optimization."""
        ...


class BaseStrategy(IStrategyExecution, IStrategyValidation, IStrategyLifecycle, IStrategyReporting):
    """
    Base implementation that all strategies MUST inherit from.
    
    This replaces all previous strategy base classes and provides
    production parity across all trading modes.
    """

    def __init__(self, strategy_id: str, config: Dict[str, Any]):
        """
        Initialize base strategy.
        
        Args:
            strategy_id: Unique identifier for this strategy instance
            config: Configuration parameters for the strategy
        """
        self.strategy_id = strategy_id
        self.config = config
        self.parameters = config.get('parameters', {})
        self._state: Dict[str, Any] = {}  # Internal strategy state
        self._warmup_complete = False
        self._context: Optional[StrategyContext] = None

    @abstractmethod
    def on_start(self, ctx: StrategyContext) -> None:
        """
        Initialize strategy state when trading begins.
        
        Called once at the beginning of backtest/paper/live session.
        Use this to set up indicators, load data, etc.
        
        Args:
            ctx: Strategy context with mode, config, portfolio state
        """
        pass

    @abstractmethod
    def on_bar(self, bar: Bar, ctx: StrategyContext) -> List[Signal]:
        """
        Process market data bar and generate trading signals.
        
        This is the MAIN strategy logic that must behave identically
        across backtest, paper, and live trading modes.
        
        Args:
            bar: OHLCV bar with price/volume data
            ctx: Strategy context with portfolio state and config
            
        Returns:
            List of trading signals (can be empty)
        """
        pass

    def on_tick(self, tick: Tick, ctx: StrategyContext) -> List[Signal]:
        """
        Process tick data (live/paper trading only).
        
        Default implementation aggregates ticks into bars.
        Override for tick-level strategies.
        
        Args:
            tick: Market tick data
            ctx: Strategy context
            
        Returns:
            List of trading signals (can be empty)
        """
        # Default: no-op (strategies can override for tick-level logic)
        return []

    def on_stop(self, ctx: StrategyContext) -> None:
        """
        Cleanup when strategy stops.
        
        Called once at the end of backtest/paper/live session.
        Use this to save state, log final metrics, etc.
        
        Args:
            ctx: Strategy context
        """
        # Default: no-op (strategies can override for cleanup)
        pass

    @abstractmethod
    def get_parameters(self) -> Dict[str, Any]:
        """
        Get strategy parameters for optimization and display.
        
        Returns:
            Dictionary of parameter names to current values
        """
        pass

    def get_state(self) -> Dict[str, Any]:
        """Get current strategy state (for debugging/monitoring)."""
        return {
            'strategy_id': self.strategy_id,
            'warmup_complete': self._warmup_complete,
            'state': self._state.copy(),
            'parameters': self.get_parameters()
        }

    def is_warmed_up(self) -> bool:
        """Check if strategy has sufficient data for reliable signals."""
        return self._warmup_complete

    def _set_warmup_complete(self) -> None:
        """Mark strategy as warmed up (call from strategy implementations)."""
        self._warmup_complete = True

    # Legacy compatibility methods (DEPRECATED - will be removed)
    def calculate_signals(self) -> None:
        """
        DEPRECATED: Legacy method from old Strategy interface.
        
        This method is deprecated and will be removed in future versions.
        Use on_bar() method instead for new strategies.
        """
        import warnings
        warnings.warn(
            "calculate_signals() is deprecated. Use on_bar() method instead.",
            DeprecationWarning,
            stacklevel=2
        )


class StrategyFactory:
    """Factory for creating strategy instances with proper configuration."""

    _registered_strategies: Dict[str, type] = {}

    @classmethod
    def register(cls, name: str, strategy_class: type) -> None:
        """Register a strategy class for creation."""
        if not issubclass(strategy_class, BaseStrategy):
            raise TypeError(f"Strategy class must inherit from BaseStrategy: {strategy_class}")
        cls._registered_strategies[name] = strategy_class

    @classmethod
    def create(cls, name: str, strategy_id: str, config: Dict[str, Any]) -> BaseStrategy:
        """Create strategy instance by name."""
        if name not in cls._registered_strategies:
            raise ValueError(f"Unknown strategy: {name}. Registered: {list(cls._registered_strategies.keys())}")
        
        strategy_class = cls._registered_strategies[name]
        return strategy_class(strategy_id, config)

    @classmethod
    def list_strategies(cls) -> List[str]:
        """List all registered strategy names."""
        return list(cls._registered_strategies.keys())


def validate_strategy_implementation(strategy: BaseStrategy) -> bool:
    """
    Validate that a strategy properly implements the interface.
    
    Args:
        strategy: Strategy instance to validate
        
    Returns:
        True if valid, raises exception if invalid
    """
    # Check required methods exist and are callable
    required_methods = ['on_start', 'on_bar', 'get_parameters']
    for method_name in required_methods:
        if not hasattr(strategy, method_name):
            raise AttributeError(f"Strategy missing required method: {method_name}")
        if not callable(getattr(strategy, method_name)):
            raise TypeError(f"Strategy method not callable: {method_name}")

    # Check strategy_id is set
    if not hasattr(strategy, 'strategy_id') or not strategy.strategy_id:
        raise ValueError("Strategy must have non-empty strategy_id")

    # Check config is dict
    if not hasattr(strategy, 'config') or not isinstance(strategy.config, dict):
        raise ValueError("Strategy must have config as dictionary")

    return True


# Register built-in strategies when module loads
def _register_builtin_strategies():
    """Register built-in strategies that come with the system."""
    # This will be populated as we migrate existing strategies
    pass

_register_builtin_strategies()