#!/usr/bin/env python3
"""
Strategy Executor Interface - Dependency Injection
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any
from src.domain.services.trading.strategy_base import BaseStrategy, Signal

class IStrategyExecutor(ABC):
    """Interface for strategy executor implementations."""
    
    @abstractmethod
    def execute_strategy(self, strategy: BaseStrategy, market_data: Dict[str, Any]) -> List[Signal]:
        """Execute strategy with market data."""
        pass
    
    @abstractmethod
    def add_strategy(self, strategy: BaseStrategy) -> None:
        """Add strategy to executor."""
        pass
    
    @abstractmethod
    def remove_strategy(self, strategy: BaseStrategy) -> None:
        """Remove strategy from executor."""
        pass
