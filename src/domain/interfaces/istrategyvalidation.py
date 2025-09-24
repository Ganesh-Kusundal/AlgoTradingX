#!/usr/bin/env python3
"""
IStrategyValidation - Segregated Interface
Extracted from BaseStrategy to follow Interface Segregation Principle
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from src.domain.value_objects.trading.strategy_types import (
    Signal, Bar, Tick, Order, Fill, StrategyContext, TradingSymbol
)

class IStrategyValidation(ABC):
    """
    SINGLE RESPONSIBILITY:  Strategy Validation
    
    This interface contains only methods related to  strategy Validation.
    Extracted from BaseStrategy to improve interface segregation.
    """

    @abstractmethod
    def validate_signal(self, signal: Signal) -> bool:
        """Validate Signal method."""
        pass
