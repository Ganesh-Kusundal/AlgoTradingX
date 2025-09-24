#!/usr/bin/env python3
"""
IStrategyReporting - Segregated Interface
Extracted from BaseStrategy to follow Interface Segregation Principle
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from src.domain.value_objects.market_data.symbol import Symbol as TradingSymbol
from src.domain.services.trading.strategy_base import Signal, Bar, Tick, Order, Fill

class IStrategyReporting(ABC):
    """
    SINGLE RESPONSIBILITY:  Strategy Reporting
    
    This interface contains only methods related to  strategy Reporting.
    Extracted from BaseStrategy to improve interface segregation.
    """

    @abstractmethod
    def get_strategy_stats(self) -> Dict[str, Any]:
        """Get Strategy Stats method."""
        pass

    @abstractmethod
    def get_positions(self) -> Dict[str, Any]:
        """Get Positions method."""
        pass

    @abstractmethod
    def get_performance(self) -> Dict[str, Any]:
        """Get Performance method."""
        pass
