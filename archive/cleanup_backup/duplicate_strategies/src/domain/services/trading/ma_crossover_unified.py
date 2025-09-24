#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Moving Average Crossover Strategy - Unified Interface Implementation.

This is the MIGRATED version of SimpleMACrossoverStrategy that implements
the unified BaseStrategy interface for production parity.

REPLACES: src/strategies/ma_crossover_strategy.py (legacy version)
"""

import numpy as np
from typing import Dict, List, Any
from collections import deque

from src.domain.services.trading.strategy_base import BaseStrategy, Signal, Bar, Tick, StrategyContext, SignalType
from src.domain.value_objects import TradingSymbol, Price


class MACrossoverStrategy(BaseStrategy):
    """
    Moving Average Crossover Strategy - Production Ready.
    
    Generates BUY signals when short MA crosses above long MA,
    SELL signals when short MA crosses below long MA.
    
    Features:
    - Production parity across backtest/paper/live modes
    - Proper warmup handling (no signals until warmup complete)
    - State management for multiple symbols
    - Parameter validation and optimization support
    """

    def __init__(self, strategy_id: str, config: Dict[str, Any]):
        """
        Initialize MA Crossover Strategy.
        
        Config parameters:
            short_window: Short MA period (default: 20)
            long_window: Long MA period (default: 50)
            symbols: List of symbols to trade (required)
        """
        super().__init__(strategy_id, config)
        
        # Extract and validate parameters
        self.short_window = self.parameters.get('short_window', 20)
        self.long_window = self.parameters.get('long_window', 50)
        
        if self.short_window >= self.long_window:
            raise ValueError(f"Short window ({self.short_window}) must be < long window ({self.long_window})")
        
        if self.short_window < 2:
            raise ValueError(f"Short window must be >= 2, got {self.short_window}")
            
        if self.long_window < 5:
            raise ValueError(f"Long window must be >= 5, got {self.long_window}")
        
        # Internal state per symbol
        self._price_history: Dict[str, deque] = {}
        self._positions: Dict[str, bool] = {}  # True=long, False=no position
        self._last_signals: Dict[str, SignalType] = {}
        
        # MA calculation cache
        self._short_ma_cache: Dict[str, float] = {}
        self._long_ma_cache: Dict[str, float] = {}

    def on_start(self, ctx: StrategyContext) -> None:
        """Initialize strategy when trading starts."""
        self._context = ctx
        
        # Initialize state for each symbol we might encounter
        symbols = self.parameters.get('symbols', [])
        for symbol in symbols:
            symbol_str = symbol if isinstance(symbol, str) else str(symbol)
            self._price_history[symbol_str] = deque(maxlen=self.long_window)
            self._positions[symbol_str] = False
            self._last_signals[symbol_str] = SignalType.HOLD
            
        print(f"[{self.strategy_id}] MA Crossover Strategy started")
        print(f"[{self.strategy_id}] Parameters: short={self.short_window}, long={self.long_window}")
        print(f"[{self.strategy_id}] Mode: {ctx.mode}")

    def on_bar(self, bar: Bar, ctx: StrategyContext) -> List[Signal]:
        """Process bar and generate signals."""
        signals = []
        symbol_str = bar.symbol.value if hasattr(bar.symbol, 'value') else str(bar.symbol)
        
        # Initialize symbol state if first time seeing it
        if symbol_str not in self._price_history:
            self._price_history[symbol_str] = deque(maxlen=self.long_window)
            self._positions[symbol_str] = False
            self._last_signals[symbol_str] = SignalType.HOLD
        
        # Add price to history
        self._price_history[symbol_str].append(float(bar.close.value))
        
        # Check if we have enough data
        if len(self._price_history[symbol_str]) < self.long_window:
            return signals  # Not enough data yet
        
        # Mark as warmed up once we have sufficient data
        if not self.is_warmed_up():
            self._set_warmup_complete()
        
        # Calculate moving averages
        prices = list(self._price_history[symbol_str])
        short_ma = np.mean(prices[-self.short_window:])
        long_ma = np.mean(prices[-self.long_window:])
        
        # Cache for monitoring
        self._short_ma_cache[symbol_str] = short_ma
        self._long_ma_cache[symbol_str] = long_ma
        
        # Generate signals based on crossover
        current_position = self._positions[symbol_str]
        last_signal = self._last_signals[symbol_str]
        
        signal_type = None
        
        if short_ma > long_ma and not current_position:
            # Golden cross - BUY signal
            signal_type = SignalType.BUY
            self._positions[symbol_str] = True
            
        elif short_ma < long_ma and current_position:
            # Death cross - SELL signal
            signal_type = SignalType.SELL
            self._positions[symbol_str] = False
        
        # Create signal if we have one and it's different from last signal
        if signal_type and signal_type != last_signal:
            signal = Signal(
                symbol=bar.symbol,
                signal_type=signal_type,
                strength=self._calculate_signal_strength(short_ma, long_ma, prices),
                price=bar.close,
                timestamp=bar.timestamp,
                strategy_id=self.strategy_id,
                metadata={
                    'short_ma': short_ma,
                    'long_ma': long_ma,
                    'short_window': self.short_window,
                    'long_window': self.long_window,
                    'crossover_type': 'golden' if signal_type == SignalType.BUY else 'death'
                }
            )
            signals.append(signal)
            self._last_signals[symbol_str] = signal_type
            
            # Log signal for monitoring (production parity)
            action = "BUY" if signal_type == SignalType.BUY else "SELL"
            print(f"[{self.strategy_id}] {action} signal for {symbol_str} at {bar.timestamp}")
            print(f"[{self.strategy_id}] Short MA: {short_ma:.2f}, Long MA: {long_ma:.2f}")
        
        return signals

    def on_tick(self, tick: Tick, ctx: StrategyContext) -> List[Signal]:
        """Handle tick data (live trading mode)."""
        # For MA crossover, we work with bars, not individual ticks
        # This could be enhanced to aggregate ticks into bars
        return []

    def on_stop(self, ctx: StrategyContext) -> None:
        """Cleanup when strategy stops."""
        print(f"[{self.strategy_id}] MA Crossover Strategy stopped")
        
        # Log final state for each symbol
        for symbol_str in self._positions:
            position = "LONG" if self._positions[symbol_str] else "FLAT"
            short_ma = self._short_ma_cache.get(symbol_str, 0.0)
            long_ma = self._long_ma_cache.get(symbol_str, 0.0)
            print(f"[{self.strategy_id}] Final state {symbol_str}: {position}, MA({short_ma:.2f}, {long_ma:.2f})")

    def get_parameters(self) -> Dict[str, Any]:
        """Get current strategy parameters."""
        return {
            'short_window': self.short_window,
            'long_window': self.long_window,
            'strategy_type': 'ma_crossover',
            'warmup_periods': self.long_window
        }

    def _calculate_signal_strength(self, short_ma: float, long_ma: float, prices: List[float]) -> float:
        """
        Calculate signal strength based on MA separation and trend consistency.
        
        Returns value between 0.0 and 1.0 indicating signal confidence.
        """
        if long_ma == 0:
            return 0.5  # Neutral if no reference price
        
        # Calculate MA separation as percentage
        ma_separation = abs(short_ma - long_ma) / long_ma
        
        # Calculate trend consistency (how many recent prices support the trend)
        recent_prices = prices[-min(5, len(prices)):]  # Last 5 bars
        if len(recent_prices) < 2:
            return 0.5
        
        # Check if recent trend is consistent with signal direction
        recent_trend_up = recent_prices[-1] > recent_prices[0]
        signal_is_buy = short_ma > long_ma
        trend_consistent = recent_trend_up == signal_is_buy
        
        # Base strength from MA separation (higher separation = higher confidence)
        base_strength = min(ma_separation * 50, 0.4)  # Cap at 0.4
        
        # Bonus for trend consistency
        trend_bonus = 0.3 if trend_consistent else 0.1
        
        # Minimum confidence
        min_strength = 0.2
        
        return max(min_strength, min(1.0, base_strength + trend_bonus))

    def get_current_state(self) -> Dict[str, Any]:
        """Get current strategy state for monitoring."""
        return {
            **self.get_state(),
            'positions': self._positions.copy(),
            'short_ma_values': self._short_ma_cache.copy(),
            'long_ma_values': self._long_ma_cache.copy(),
            'data_points_per_symbol': {
                symbol: len(history) for symbol, history in self._price_history.items()
            }
        }


# Register the strategy
from src.domain.services.trading.strategy_base import StrategyFactory
StrategyFactory.register('ma_crossover', MACrossoverStrategy)