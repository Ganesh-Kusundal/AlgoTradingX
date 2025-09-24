#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Simulated broker adapter for backtesting.
"""

import logging
from typing import List, Dict, Any, Optional
from datetime import datetime

# Port imports
from src.application.ports.broker_port import BrokerPort

# Domain imports
from src.domain.value_objects import TradingSymbol, Price, Quantity, Money
from src.domain.entities.trading.order import Order, OrderType, OrderStatus, OrderSide
from src.domain.entities.trading.trade import Trade

# Core event imports
from src.domain.value_objects.execution.event import OrderEvent, FillEvent

logger = logging.getLogger(__name__)


class SimulatedBrokerAdapter(BrokerPort):
    """Simulated broker adapter for backtesting."""
    
    def __init__(
        self,
        market_data_port,
        slippage_percentage: float = 0.001,
        commission_rate: float = 0.0001
    ):
        """
        Initialize simulated broker.
        
        Args:
            market_data_port: Market data port for price simulation
            slippage_percentage: Slippage percentage (default: 0.1%)
            commission_rate: Commission rate (default: 0.01%)
        """
        self.market_data_port = market_data_port
        self.slippage_percentage = slippage_percentage
        self.commission_rate = commission_rate
        self._orders = {}
        self._trades = []
        
    def submit_order(self, order: Order) -> str:
        """
        Submit an order to the broker.
        
        Args:
            order: Order to submit
            
        Returns:
            Order ID
        """
        try:
            # Store order
            self._orders[order.order_id] = order
            
            # Immediately fill market orders in simulation
            if order.order_type == OrderType.MARKET:
                self._fill_order(order)
                
            logger.info(f"Order submitted: {order.order_id}")
            return order.order_id
            
        except Exception as e:
            logger.error(f"Error submitting order {order.order_id}: {e}")
            order.status = OrderStatus.REJECTED
            raise
            
    def cancel_order(self, order_id: str) -> bool:
        """
        Cancel an order.
        
        Args:
            order_id: ID of order to cancel
            
        Returns:
            True if order was cancelled, False otherwise
        """
        if order_id in self._orders:
            order = self._orders[order_id]
            if order.status in [OrderStatus.NEW, OrderStatus.PARTIALLY_FILLED]:
                order.status = OrderStatus.CANCELLED
                logger.info(f"Order cancelled: {order_id}")
                return True
                
        logger.warning(f"Cannot cancel order {order_id}")
        return False
        
    def get_order_status(self, order_id: str) -> OrderStatus:
        """
        Get the status of an order.
        
        Args:
            order_id: ID of order to check
            
        Returns:
            Order status
        """
        if order_id in self._orders:
            return self._orders[order_id].status
        return OrderStatus.UNKNOWN
        
    def get_account_info(self) -> Dict[str, Any]:
        """
        Get account information.
        
        Returns:
            Dictionary with account information
        """
        # In simulation, we return basic account info
        return {
            "cash": 100000.0,
            "positions": {},
            "equity": 100000.0,
            "free_margin": 100000.0,
            "used_margin": 0.0
        }
        
    def _fill_order(self, order: Order):
        """
        Fill an order in simulation.
        
        Args:
            order: Order to fill
        """
        try:
            # Get current market price
            latest_data = self.market_data_port.get_latest_data([order.symbol], limit=1)
            if order.symbol in latest_data and latest_data[order.symbol]:
                current_price = latest_data[order.symbol][0]['close']
                
                # Apply slippage
                if order.side == OrderSide.BUY:
                    fill_price = current_price * (1 + self.slippage_percentage)
                else:
                    fill_price = current_price * (1 - self.slippage_percentage)
                    
                # Calculate commission
                quantity = float(order.quantity.amount)
                notional = fill_price * quantity
                commission = notional * self.commission_rate
                
                # Create fill
                fill = FillEvent(
                    order_id=order.order_id,
                    symbol=order.symbol,
                    quantity=order.quantity,
                    price=Price(fill_price),
                    commission=Money(commission, "INR"),
                    timestamp=datetime.now()
                )
                
                # Update order status
                order.status = OrderStatus.FILLED
                order.filled_quantity = order.quantity
                
                # Store trade
                trade = Trade(
                    trade_id=f"trade_{len(self._trades)}",
                    order_id=order.order_id,
                    symbol=order.symbol,
                    quantity=order.quantity,
                    price=Price(fill_price),
                    commission=Money(commission, "INR"),
                    timestamp=datetime.now()
                )
                self._trades.append(trade)
                
                logger.info(f"Order filled: {order.order_id} at {fill_price}")
                
            else:
                logger.warning(f"No market data for {order.symbol}")
                order.status = OrderStatus.REJECTED
                
        except Exception as e:
            logger.error(f"Error filling order {order.order_id}: {e}")
            order.status = OrderStatus.REJECTED
            raise
            
    def close(self):
        """Clean up resources."""
        logger.info("Simulated broker adapter closed")