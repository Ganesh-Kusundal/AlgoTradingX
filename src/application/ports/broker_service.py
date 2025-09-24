#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Broker Service Port

This module defines the abstract interface for broker operations.
NO implementation details - only the contract for trading operations.

SEPARATION OF CONCERNS:
- Application layer defines WHAT broker operations are needed
- Adapter layer implements HOW broker APIs are called
- Domain layer remains pure with no external service knowledge
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from datetime import datetime

from src.domain.entities.trading.order import Order, OrderSide
from src.domain.entities.trading.trade import Trade, PositionSide
from src.domain.value_objects.market_data.symbol import Symbol
from src.domain.value_objects.portfolio.money import Money


class BrokerService(ABC):
    """
    Abstract service interface for broker operations.
    
    This port defines the contract for broker interactions without
    specifying implementation details (API endpoints, authentication, etc.).
    """
    
    @abstractmethod
    def place_order(self, order: Order) -> 'OrderResult':
        """
        Place an order with the broker.
        
        Args:
            order: Order domain entity to place
            
        Returns:
            OrderResult with broker response
        """
        pass
    
    @abstractmethod
    def cancel_order(self, order_id: str) -> 'CancelResult':
        """
        Cancel an existing order.
        
        Args:
            order_id: Unique order identifier
            
        Returns:
            CancelResult with cancellation status
        """
        pass
    
    @abstractmethod
    def get_order_status(self, order_id: str) -> 'OrderStatus':
        """
        Get current status of an order.
        
        Args:
            order_id: Unique order identifier
            
        Returns:
            OrderStatus with current order state
        """
        pass
    
    @abstractmethod
    def get_account_balance(self) -> Money:
        """
        Get current account balance.
        
        Returns:
            Money representing available balance
        """
        pass
    
    @abstractmethod
    def get_positions(self) -> Dict[str, 'Position']:
        """
        Get current positions from broker.
        
        Returns:
            Dictionary mapping symbol strings to position information
        """
        pass
    
    @abstractmethod
    def get_trade_history(self, start_date: Optional[datetime] = None,
                         end_date: Optional[datetime] = None) -> List[Trade]:
        """
        Get trade history from broker.
        
        Args:
            start_date: Optional start date filter
            end_date: Optional end date filter
            
        Returns:
            List of trade domain entities
        """
        pass
    
    @abstractmethod
    def is_market_open(self) -> bool:
        """
        Check if market is currently open.
        
        Returns:
            True if market is open, False otherwise
        """
        pass
    
    @abstractmethod
    def get_buying_power(self) -> Money:
        """
        Get available buying power.
        
        Returns:
            Money representing available buying power
        """
        pass


class OrderResult:
    """Result of order placement operation."""
    
    def __init__(self, success: bool, order_id: Optional[str] = None, 
                 error_message: Optional[str] = None):
        self.success = success
        self.order_id = order_id
        self.error_message = error_message
    
    @classmethod
    def success_result(cls, order_id: str) -> 'OrderResult':
        """Create successful order result."""
        return cls(success=True, order_id=order_id)
    
    @classmethod
    def failure_result(cls, error_message: str) -> 'OrderResult':
        """Create failed order result."""
        return cls(success=False, error_message=error_message)


class CancelResult:
    """Result of order cancellation operation."""
    
    def __init__(self, success: bool, error_message: Optional[str] = None):
        self.success = success
        self.error_message = error_message
    
    @classmethod
    def success_result(cls) -> 'CancelResult':
        """Create successful cancel result."""
        return cls(success=True)
    
    @classmethod
    def failure_result(cls, error_message: str) -> 'CancelResult':
        """Create failed cancel result."""
        return cls(success=False, error_message=error_message)


class OrderStatus:
    """Order status information."""
    
    def __init__(self, order_id: str, status: str, filled_quantity: int = 0,
                 remaining_quantity: int = 0, average_fill_price: Optional[Money] = None):
        self.order_id = order_id
        self.status = status
        self.filled_quantity = filled_quantity
        self.remaining_quantity = remaining_quantity
        self.average_fill_price = average_fill_price
    
    def is_filled(self) -> bool:
        """Check if order is completely filled."""
        return self.status.upper() == 'FILLED'
    
    def is_cancelled(self) -> bool:
        """Check if order is cancelled."""
        return self.status.upper() == 'CANCELLED'
    
    def is_pending(self) -> bool:
        """Check if order is still pending."""
        return self.status.upper() in ['PENDING', 'NEW', 'PARTIALLY_FILLED']


class Position:
    """Position information from broker."""
    
    def __init__(self, symbol: Symbol, quantity: int, average_cost: Money,
                 market_value: Money, unrealized_pnl: Money):
        self.symbol = symbol
        self.quantity = quantity
        self.average_cost = average_cost
        self.market_value = market_value
        self.unrealized_pnl = unrealized_pnl
    
    def is_long(self) -> bool:
        """Check if position is long."""
        return self.quantity > 0
    
    def is_short(self) -> bool:
        """Check if position is short."""
        return self.quantity < 0
    
    def is_flat(self) -> bool:
        """Check if position is flat (no position)."""
        return self.quantity == 0