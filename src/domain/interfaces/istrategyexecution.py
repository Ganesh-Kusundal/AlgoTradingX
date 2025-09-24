#!/usr/bin/env python3
"""
IStrategyExecution - Segregated Interface
Extracted from BaseStrategy to follow Interface Segregation Principle
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from src.domain.value_objects.trading.strategy_types import (
    Signal, Bar, Tick, Order, Fill, StrategyContext, TradingSymbol
)

class IStrategyExecution(ABC):
    """
    SINGLE RESPONSIBILITY:  Strategy Execution
    
    This interface contains only methods related to  strategy Execution.
    Extracted from BaseStrategy to improve interface segregation.
    """

    @abstractmethod
    def on_bar(self, bar: Bar) -> None:
        """On Bar method."""
        pass

    @abstractmethod
    def on_tick(self, tick: Tick) -> None:
        """On Tick method."""
        pass

    @abstractmethod
    def on_signal(self, signal: Signal) -> None:
        """On Signal method."""
        pass

    @abstractmethod
    def on_order(self, order: Order) -> None:
        """On Order method."""
        pass

    @abstractmethod
    def on_fill(self, fill: Fill) -> None:
        """On Fill method."""
        pass
