#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Order Repository Port

This module defines the abstract interface for order data access.
NO implementation details - only the contract for data operations.

SEPARATION OF CONCERNS:
- Application layer defines WHAT data operations are needed
- Adapter layer implements HOW data is accessed (SQL, NoSQL, files, etc.)
- Domain layer remains pure with no data access concerns
"""

from abc import ABC, abstractmethod
from typing import List, Optional
from datetime import datetime

from src.domain.entities.trading.order import Order, OrderStatus
from src.domain.value_objects.market_data.symbol import Symbol


class OrderRepository(ABC):
    """
    Abstract repository interface for order data access.
    
    This port defines the contract for order persistence without
    specifying implementation details (database, file system, etc.).
    """
    
    @abstractmethod
    def save(self, order: Order) -> None:
        """
        Save order.
        
        Args:
            order: Order domain entity to save
        """
        pass
    
    @abstractmethod
    def get_by_id(self, order_id: str) -> Optional[Order]:
        """
        Get order by ID.
        
        Args:
            order_id: Unique order identifier
            
        Returns:
            Order domain entity or None if not found
        """
        pass
    
    @abstractmethod
    def get_by_status(self, status: OrderStatus) -> List[Order]:
        """
        Get orders by status.
        
        Args:
            status: Order status to filter by
            
        Returns:
            List of order domain entities
        """
        pass
    
    @abstractmethod
    def get_by_symbol(self, symbol: Symbol) -> List[Order]:
        """
        Get orders by symbol.
        
        Args:
            symbol: Trading symbol to filter by
            
        Returns:
            List of order domain entities
        """
        pass
    
    @abstractmethod
    def get_orders_in_date_range(self, start_date: datetime, 
                                end_date: datetime) -> List[Order]:
        """
        Get orders within date range.
        
        Args:
            start_date: Start date for filter
            end_date: End date for filter
            
        Returns:
            List of order domain entities
        """
        pass
    
    @abstractmethod
    def update_status(self, order_id: str, status: OrderStatus) -> None:
        """
        Update order status.
        
        Args:
            order_id: Unique order identifier
            status: New order status
        """
        pass
    
    @abstractmethod
    def get_active_orders(self) -> List[Order]:
        """
        Get all active (pending) orders.
        
        Returns:
            List of active order domain entities
        """
        pass
    
    @abstractmethod
    def delete(self, order_id: str) -> None:
        """
        Delete order by ID.
        
        Args:
            order_id: Unique order identifier
        """
        pass