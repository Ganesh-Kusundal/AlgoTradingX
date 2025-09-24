#!/usr/bin/env python3
"""
Portfolio Manager Interface - Dependency Injection
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List
from src.domain.value_objects.portfolio.money import Money
from src.domain.value_objects.market_data.symbol import Symbol as TradingSymbol

class IPortfolioManager(ABC):
    """Interface for portfolio manager implementations."""
    
    @abstractmethod
    def get_cash_balance(self) -> Money:
        """Get current cash balance."""
        pass
    
    @abstractmethod
    def update_position(self, symbol: TradingSymbol, quantity: int, price: float) -> None:
        """Update position for symbol."""
        pass
    
    @abstractmethod
    def get_portfolio_value(self) -> Money:
        """Get total portfolio value."""
        pass
    
    @abstractmethod
    def get_positions(self) -> Dict[str, Any]:
        """Get all positions."""
        pass
