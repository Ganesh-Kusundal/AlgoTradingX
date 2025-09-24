#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Simulated Broker Service Adapter

This module implements broker operations for simulation/backtesting.
Contains ALL external service simulation logic.

SEPARATION OF CONCERNS:
- This adapter handles ALL broker simulation concerns
- Business logic has NO knowledge of simulation implementation
- External API calls are simulated here, not in business logic
"""

import logging
import uuid
from typing import List, Dict, Optional
from datetime import datetime
from decimal import Decimal

from src.application.ports.broker_service import (
    BrokerService, OrderResult, CancelResult, OrderStatus, Position
)
from src.application.ports.market_data_service import MarketDataService
from src.domain.entities.trading.order import Order
from src.domain.entities.trading.trade import Trade, PositionSide
from src.domain.value_objects.market_data.symbol import Symbol
from src.domain.value_objects.portfolio.money import Money
from src.domain.value_objects.portfolio.price import Price
from src.domain.value_objects.portfolio.quantity import Quantity

logger = logging.getLogger(__name__)


class SimulatedBrokerService(BrokerService):
    """
    Simulated broker service for backtesting and testing.
    
    Contains ALL simulation logic:
    - Order simulation
    - Fill simulation with slippage
    - Commission calculation
    - Position tracking
    - Account balance simulation
    """
    
    def __init__(self, 
                 market_data_service: MarketDataService,
                 initial_balance: Money = Money(value=Decimal('100000')),
                 commission_rate: Decimal = Decimal('0.001'),
                 slippage_rate: Decimal = Decimal('0.0005')):
        """
        Initialize simulated broker service.
        
        Args:
            market_data_service: Service for getting market prices
            initial_balance: Starting account balance
            commission_rate: Commission rate (0.1% default)
            slippage_rate: Slippage rate (0.05% default)
        """
        self.market_data_service = market_data_service
        self.initial_balance = initial_balance
        self.commission_rate = commission_rate
        self.slippage_rate = slippage_rate
        
        # Simulation state - all external service concerns
        self._account_balance = initial_balance
        self._orders: Dict[str, Order] = {}
        self._positions: Dict[str, Position] = {}
        self._trades: List[Trade] = []
        self._order_counter = 0
        
        logger.info(f"Simulated broker service initialized with balance: {initial_balance}")
    
    def place_order(self, order: Order) -> OrderResult:
        """
        Place order in simulation - handles all external service simulation.
        
        Args:
            order: Order domain entity
            
        Returns:
            OrderResult with simulation response
        """
        try:
            # Generate order ID - external service concern
            order_id = str(uuid.uuid4())
            self._order_counter += 1
            
            # Store order - external service state management
            self._orders[order_id] = order
            
            # Simulate order processing - external service logic
            if order.order_type.value == "MARKET":
                # Market orders fill immediately in simulation
                fill_result = self._simulate_order_fill(order, order_id)
                if fill_result:
                    logger.info(f"Market order filled immediately: {order_id}")
                    return OrderResult.success_result(order_id)
                else:
                    logger.warning(f"Market order failed to fill: {order_id}")
                    return OrderResult.failure_result("Failed to get market price")
            else:
                # Limit orders remain pending in simulation
                logger.info(f"Limit order placed: {order_id}")
                return OrderResult.success_result(order_id)
                
        except Exception as e:
            logger.error(f"Failed to place order: {e}")
            return OrderResult.failure_result(str(e))
    
    def cancel_order(self, order_id: str) -> CancelResult:
        """Cancel order in simulation - external service simulation."""
        try:
            if order_id not in self._orders:
                return CancelResult.failure_result("Order not found")
            
            order = self._orders[order_id]
            
            # Simulate cancellation logic - external service concern
            if order.status.value in ["FILLED", "CANCELLED"]:
                return CancelResult.failure_result("Order cannot be cancelled")
            
            # Update order status - external service state
            order.status = order.status.__class__("CANCELLED")
            
            logger.info(f"Order cancelled: {order_id}")
            return CancelResult.success_result()
            
        except Exception as e:
            logger.error(f"Failed to cancel order {order_id}: {e}")
            return CancelResult.failure_result(str(e))
    
    def get_order_status(self, order_id: str) -> OrderStatus:
        """Get order status from simulation - external service query."""
        if order_id not in self._orders:
            return OrderStatus(order_id, "NOT_FOUND")
        
        order = self._orders[order_id]
        
        # Convert domain order to external service format
        return OrderStatus(
            order_id=order_id,
            status=order.status.value,
            filled_quantity=order.quantity if order.status.value == "FILLED" else 0,
            remaining_quantity=0 if order.status.value == "FILLED" else order.quantity,
            average_fill_price=self._get_last_fill_price(order_id)
        )
    
    def get_account_balance(self) -> Money:
        """Get account balance from simulation - external service query."""
        return self._account_balance
    
    def get_positions(self) -> Dict[str, Position]:
        """Get positions from simulation - external service query."""
        return self._positions.copy()
    
    def get_trade_history(self, start_date: Optional[datetime] = None,
                         end_date: Optional[datetime] = None) -> List[Trade]:
        """Get trade history from simulation - external service query."""
        trades = self._trades
        
        # Filter by date if provided - external service filtering
        if start_date:
            trades = [t for t in trades if hasattr(t, 'timestamp') and t.timestamp >= start_date]
        
        if end_date:
            trades = [t for t in trades if hasattr(t, 'timestamp') and t.timestamp <= end_date]
        
        return trades
    
    def is_market_open(self) -> bool:
        """Check if market is open in simulation - external service query."""
        # Simulate market hours - external service logic
        now = datetime.now()
        hour = now.hour
        
        # Simulate 9 AM to 4 PM market hours
        return 9 <= hour < 16
    
    def get_buying_power(self) -> Money:
        """Get buying power from simulation - external service calculation."""
        # Simple simulation - buying power equals cash balance
        return self._account_balance
    
    def _simulate_order_fill(self, order: Order, order_id: str) -> bool:
        """
        Simulate order fill with slippage and commission.
        
        This is pure external service simulation logic.
        """
        try:
            # Get market price - external service call
            current_price = self.market_data_service.get_real_time_price(order.symbol)
            
            if not current_price:
                logger.warning(f"No market price available for {order.symbol.value}")
                return False
            
            # Calculate fill price with slippage - external service logic
            if order.side.value == "BUY":
                fill_price = Price(value=current_price.value * (1 + self.slippage_rate))
            else:
                fill_price = Price(value=current_price.value * (1 - self.slippage_rate))
            
            # Calculate trade value and commission - external service calculation
            trade_value = order.quantity.value * fill_price.value
            commission = trade_value * self.commission_rate
            
            # Check if sufficient balance for buy orders - external service validation
            if order.side.value == "BUY":
                total_cost = trade_value + commission
                if self._account_balance.value < total_cost:
                    logger.warning(f"Insufficient balance for order {order_id}")
                    return False
            
            # Update account balance - external service state management
            if order.side.value == "BUY":
                self._account_balance = Money(value=self._account_balance.value - trade_value - commission)
            else:
                self._account_balance = Money(value=self._account_balance.value + trade_value - commission)
            
            # Update positions - external service position tracking
            self._update_position(order.symbol, order.quantity, fill_price, order.side.value)
            
            # Create trade record - external service record keeping
            trade = Trade(
                symbol=order.symbol,
                quantity=order.quantity,
                price=fill_price,
                side=PositionSide.LONG if order.side.value == "BUY" else PositionSide.SHORT
            )
            self._trades.append(trade)
            
            # Update order status - external service state
            order.status = order.status.__class__("FILLED")
            
            logger.info(f"Order filled: {order_id} at {fill_price.value} with commission {commission}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to simulate order fill: {e}")
            return False
    
    def _update_position(self, symbol: Symbol, quantity: Quantity, price: Price, side: str) -> None:
        """Update position tracking - external service position management."""
        symbol_str = symbol.value
        
        if symbol_str not in self._positions:
            # New position
            self._positions[symbol_str] = Position(
                symbol=symbol,
                quantity=quantity.value if side == "BUY" else -quantity.value,
                average_cost=Money(value=price.value),
                market_value=Money(value=price.value * quantity.value),
                unrealized_pnl=Money(value=Decimal('0'))
            )
        else:
            # Update existing position - external service position calculation
            existing = self._positions[symbol_str]
            
            if side == "BUY":
                new_quantity = existing.quantity + quantity.value
                if existing.quantity != 0:
                    # Calculate new average cost
                    total_cost = (existing.average_cost.value * existing.quantity +
                                price.value * quantity.value)
                    new_avg_cost = Money(value=total_cost / new_quantity)
                else:
                    new_avg_cost = Money(value=price.value)
            else:  # SELL
                new_quantity = existing.quantity - quantity.value
                new_avg_cost = existing.average_cost  # Keep same average cost on sell

            self._positions[symbol_str] = Position(
                symbol=symbol,
                quantity=new_quantity,
                average_cost=new_avg_cost,
                market_value=Money(value=price.value * abs(new_quantity)),
                unrealized_pnl=Money(value=Decimal('0'))  # Would need current price to calculate
            )
    
    def _get_last_fill_price(self, order_id: str) -> Optional[Money]:
        """Get last fill price for order - external service query."""
        # In simulation, we don't track individual fills per order
        # This would be more complex in a real broker adapter
        return None
    
    def reset_simulation(self) -> None:
        """Reset simulation state - external service utility."""
        self._account_balance = self.initial_balance
        self._orders.clear()
        self._positions.clear()
        self._trades.clear()
        self._order_counter = 0
        
        logger.info("Simulation state reset")
    
    def get_simulation_stats(self) -> Dict[str, any]:
        """Get simulation statistics - external service reporting."""
        return {
            'total_orders': len(self._orders),
            'total_trades': len(self._trades),
            'current_balance': float(self._account_balance.value),
            'positions_count': len(self._positions),
            'filled_orders': len([o for o in self._orders.values() if o.status.value == "FILLED"])
        }