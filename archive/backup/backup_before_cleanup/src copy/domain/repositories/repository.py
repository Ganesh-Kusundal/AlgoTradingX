#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Repository pattern implementation for data access."""

from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any, TypeVar, Generic
from datetime import datetime
import logging
from .exceptions import DatabaseError

logger = logging.getLogger(__name__)

T = TypeVar('T')

class Repository(Generic[T], ABC):
    """
    Abstract base class for all repositories.
    Generic type T represents the entity type.
    """
    @abstractmethod
    def get(self, id: str) -> Optional[T]:
        """Get entity by ID."""
        pass
    
    @abstractmethod
    def get_all(self) -> List[T]:
        """Get all entities."""
        pass
    
    @abstractmethod
    def add(self, entity: T) -> None:
        """Add new entity."""
        pass
    
    @abstractmethod
    def update(self, entity: T) -> None:
        """Update existing entity."""
        pass
    
    @abstractmethod
    def delete(self, id: str) -> None:
        """Delete entity by ID."""
        pass

class MarketDataRepository(Repository[Dict[str, Any]]):
    """Repository for market data access."""
    @abstractmethod
    def get_data_range(self, symbol: str, start_date: datetime,
                      end_date: datetime) -> List[Dict[str, Any]]:
        """Get market data for date range."""
        pass
    
    @abstractmethod
    def get_latest_price(self, symbol: str) -> Optional[float]:
        """Get latest price for symbol."""
        pass

class TradeRepository(Repository[Dict[str, Any]]):
    """Repository for trade data access."""
    @abstractmethod
    def get_trades_by_symbol(self, symbol: str) -> List[Dict[str, Any]]:
        """Get all trades for a symbol."""
        pass
    
    @abstractmethod
    def get_trades_by_date_range(self, start_date: datetime,
                               end_date: datetime) -> List[Dict[str, Any]]:
        """Get trades within date range."""
        pass

class PositionRepository(Repository[Dict[str, Any]]):
    """Repository for position data access."""
    @abstractmethod
    def get_position(self, symbol: str) -> Optional[Dict[str, Any]]:
        """Get current position for symbol."""
        pass
    
    @abstractmethod
    def get_all_positions(self) -> Dict[str, Dict[str, Any]]:
        """Get all current positions."""
        pass

class UnitOfWork:
    """
    Unit of Work pattern implementation.
    Manages transaction boundaries and provides repository access.
    """
    def __init__(self):
        self._market_data_repo: Optional[MarketDataRepository] = None
        self._trade_repo: Optional[TradeRepository] = None
        self._position_repo: Optional[PositionRepository] = None
    
    @property
    def market_data(self) -> MarketDataRepository:
        """Get market data repository."""
        if not self._market_data_repo:
            raise DatabaseError("Market data repository not initialized", "ACCESS")
        return self._market_data_repo
    
    @property
    def trades(self) -> TradeRepository:
        """Get trade repository."""
        if not self._trade_repo:
            raise DatabaseError("Trade repository not initialized", "ACCESS")
        return self._trade_repo
    
    @property
    def positions(self) -> PositionRepository:
        """Get position repository."""
        if not self._position_repo:
            raise DatabaseError("Position repository not initialized", "ACCESS")
        return self._position_repo
    
    def __enter__(self):
        """Start transaction."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """End transaction."""
        if exc_type is not None:
            self.rollback()
        else:
            self.commit()
    
    @abstractmethod
    def commit(self):
        """Commit transaction."""
        pass
    
    @abstractmethod
    def rollback(self):
        """Rollback transaction."""
        pass