#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Portfolio Repository Port

This module defines the abstract interface for portfolio data access.
NO implementation details - only the contract for data operations.

SEPARATION OF CONCERNS:
- Application layer defines WHAT data operations are needed
- Adapter layer implements HOW data is accessed (SQL, NoSQL, files, etc.)
- Domain layer remains pure with no data access concerns
"""

from abc import ABC, abstractmethod
from typing import List, Optional, Dict
from datetime import datetime

from src.domain.entities.portfolio.portfolio import Portfolio, Trade
from src.domain.value_objects.market_data.symbol import Symbol


class PortfolioRepository(ABC):
    """
    Abstract repository interface for portfolio data access.
    
    This port defines the contract for portfolio persistence without
    specifying implementation details (database, file system, etc.).
    """
    
    @abstractmethod
    def get_by_id(self, portfolio_id: str) -> Optional[Portfolio]:
        """
        Get portfolio by ID.
        
        Args:
            portfolio_id: Unique portfolio identifier
            
        Returns:
            Portfolio domain entity or None if not found
        """
        pass
    
    @abstractmethod
    def save(self, portfolio: Portfolio, portfolio_id: str) -> None:
        """
        Save portfolio state.
        
        Args:
            portfolio: Portfolio domain entity to save
            portfolio_id: Unique portfolio identifier
        """
        pass
    
    @abstractmethod
    def get_all_portfolios(self) -> List[tuple[str, Portfolio]]:
        """
        Get all portfolios.
        
        Returns:
            List of (portfolio_id, portfolio) tuples
        """
        pass
    
    @abstractmethod
    def delete(self, portfolio_id: str) -> None:
        """
        Delete portfolio by ID.
        
        Args:
            portfolio_id: Unique portfolio identifier
        """
        pass
    
    @abstractmethod
    def get_trade_history(self, portfolio_id: str, 
                         start_date: Optional[datetime] = None,
                         end_date: Optional[datetime] = None) -> List[Trade]:
        """
        Get trade history for portfolio.
        
        Args:
            portfolio_id: Unique portfolio identifier
            start_date: Optional start date filter
            end_date: Optional end date filter
            
        Returns:
            List of trade domain entities
        """
        pass
    
    @abstractmethod
    def save_trade(self, portfolio_id: str, trade: Trade) -> None:
        """
        Save individual trade.
        
        Args:
            portfolio_id: Unique portfolio identifier
            trade: Trade domain entity to save
        """
        pass
    
    @abstractmethod
    def get_portfolio_value_history(self, portfolio_id: str,
                                  start_date: Optional[datetime] = None,
                                  end_date: Optional[datetime] = None) -> List[tuple[datetime, float]]:
        """
        Get portfolio value history.
        
        Args:
            portfolio_id: Unique portfolio identifier
            start_date: Optional start date filter
            end_date: Optional end date filter
            
        Returns:
            List of (timestamp, portfolio_value) tuples
        """
        pass