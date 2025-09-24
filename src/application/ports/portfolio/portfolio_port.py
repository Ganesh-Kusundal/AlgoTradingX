#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Portfolio Port

Application-level interface for portfolio operations.
Defines what portfolio capabilities the application layer needs.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from dataclasses import dataclass

from src.domain.value_objects.market_data.symbol import Symbol
from src.domain.value_objects.portfolio.price import Price
from src.domain.value_objects.portfolio.money import Money


@dataclass
class PortfolioSnapshot:
    """Snapshot of portfolio state at a point in time."""
    portfolio_id: str
    total_value: Money
    cash_balance: Money
    positions: Dict[str, Dict[str, Any]]  # symbol -> position details
    timestamp: str


class PortfolioPort(ABC):
    """
    Application port for portfolio operations.
    
    Defines WHAT portfolio operations the application layer needs,
    not HOW to implement them (infrastructure detail).
    """
    
    @abstractmethod
    async def create_portfolio(self, initial_cash: float) -> str:
        """
        Create a new portfolio with initial cash balance.
        
        Args:
            initial_cash: Starting cash amount
            
        Returns:
            Portfolio identifier
        """
        pass
    
    @abstractmethod
    async def get_portfolio_snapshot(self, portfolio_id: str) -> PortfolioSnapshot:
        """
        Get current portfolio snapshot.
        
        Args:
            portfolio_id: Portfolio identifier
            
        Returns:
            Current portfolio state
        """
        pass
    
    @abstractmethod
    async def buy_position(self,
                          portfolio_id: str,
                          symbol: Symbol,
                          quantity: int,
                          price: Price) -> bool:
        """
        Execute buy order for portfolio.
        
        Args:
            portfolio_id: Portfolio identifier
            symbol: Symbol to buy
            quantity: Number of shares
            price: Execution price
            
        Returns:
            True if successful
        """
        pass
    
    @abstractmethod
    async def sell_position(self,
                           portfolio_id: str,
                           symbol: Symbol,
                           quantity: int,
                           price: Price) -> bool:
        """
        Execute sell order for portfolio.
        
        Args:
            portfolio_id: Portfolio identifier
            symbol: Symbol to sell
            quantity: Number of shares
            price: Execution price
            
        Returns:
            True if successful
        """
        pass
    
    @abstractmethod
    async def update_cash_balance(self,
                                 portfolio_id: str,
                                 new_balance: Money) -> bool:
        """
        Update portfolio cash balance.
        
        Args:
            portfolio_id: Portfolio identifier
            new_balance: New cash balance
            
        Returns:
            True if successful
        """
        pass
    
    @abstractmethod
    async def get_position_value(self,
                                portfolio_id: str,
                                symbol: Symbol,
                                current_price: Price) -> Money:
        """
        Get current value of position at market price.
        
        Args:
            portfolio_id: Portfolio identifier
            symbol: Symbol to value
            current_price: Current market price
            
        Returns:
            Position value
        """
        pass

