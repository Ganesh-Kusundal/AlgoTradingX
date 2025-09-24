#!/usr/bin/env python3
"""
Risk Manager Interface - Dependency Injection
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List
from src.domain.value_objects.market_data.symbol import Symbol as TradingSymbol

class IRiskManager(ABC):
    """Interface for risk manager implementations."""
    
    @abstractmethod
    def check_risk_limits(self, symbol: TradingSymbol, quantity: int, price: float) -> bool:
        """Check if trade violates risk limits."""
        pass
    
    @abstractmethod
    def calculate_position_size(self, symbol: TradingSymbol, price: float) -> int:
        """Calculate appropriate position size."""
        pass
    
    @abstractmethod
    def get_risk_metrics(self) -> Dict[str, Any]:
        """Get current risk metrics."""
        pass
