#!/usr/bin/env python3
"""
IStrategyLifecycle - Segregated Interface
Extracted from BaseStrategy to follow Interface Segregation Principle
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from src.domain.value_objects.trading.strategy_types import (
    Signal, Bar, Tick, Order, Fill, StrategyContext, TradingSymbol
)

class IStrategyLifecycle(ABC):
    """
    SINGLE RESPONSIBILITY:  Strategy Lifecycle
    
    This interface contains only methods related to  strategy Lifecycle.
    Extracted from BaseStrategy to improve interface segregation.
    """

    @abstractmethod
    def initialize(self) -> None:
        """Initialize method."""
        pass

    @abstractmethod
    def cleanup(self) -> None:
        """Cleanup method."""
        pass
