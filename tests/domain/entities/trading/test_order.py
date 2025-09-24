#!/usr/bin/env python3
"""
Order Entity Tests - Accurate Tests for Current Implementation
"""

import pytest
from decimal import Decimal
from datetime import datetime

from src.domain.entities.trading.order import Order, OrderType, OrderSide, OrderStatus
from src.domain.value_objects.market_data.symbol import Symbol
from src.domain.value_objects.portfolio.price import Price
from src.domain.value_objects.portfolio.quantity import Quantity


class TestOrder:
    """Test Order entity with current implementation."""
    
    def test_order_creation(self):
        """Test order creation with required parameters."""
        # Arrange
        symbol = Symbol(value="AAPL")
        quantity = Quantity(value=100)
        price = Price(value=Decimal('150'))
        order_type = OrderType.LIMIT
        side = OrderSide.BUY
        
        # Act
        order = Order(
            symbol=symbol,
            quantity=quantity,
            price=price,
            order_type=order_type,
            side=side
        )
        
        # Assert
        assert order.symbol.value == "AAPL"
        assert order.quantity.value == 100
        assert order.price.value == Decimal('150')
        assert order.order_type == OrderType.LIMIT
        assert order.side == OrderSide.BUY
        assert order.status == OrderStatus.PENDING
        assert order.id is not None
        assert order.created_at is not None
        assert order.filled_quantity.value == 0
    
    def test_market_order_creation(self):
        """Test market order creation."""
        # Arrange
        symbol = Symbol(value="AAPL")
        quantity = Quantity(value=100)
        
        # Act
        order = Order(
            symbol=symbol,
            quantity=quantity,
            order_type=OrderType.MARKET,
            side=OrderSide.BUY
        )
        
        # Assert
        assert order.order_type == OrderType.MARKET
        assert order.price is None  # Market orders don't have price
        assert order.status == OrderStatus.PENDING
    
    def test_fill_order_partial(self):
        """Test partial order fill."""
        # Arrange
        order = Order(
            symbol=Symbol(value="AAPL"),
            quantity=Quantity(value=100),
            price=Price(value=Decimal('150')),
            order_type=OrderType.LIMIT,
            side=OrderSide.BUY
        )
        
        fill_quantity = Quantity(value=50)
        fill_price = Price(value=Decimal('149'))
        
        # Act
        order.fill(fill_quantity, fill_price)
        
        # Assert
        assert order.filled_quantity.value == 50
        assert order.status == OrderStatus.PARTIALLY_FILLED
        assert order.last_fill_price.value == Decimal('149')
        assert order.last_fill_time is not None
    
    def test_fill_order_complete(self):
        """Test complete order fill."""
        # Arrange
        order = Order(
            symbol=Symbol(value="AAPL"),
            quantity=Quantity(value=100),
            price=Price(value=Decimal('150')),
            order_type=OrderType.LIMIT,
            side=OrderSide.BUY
        )
        
        fill_quantity = Quantity(value=100)
        fill_price = Price(value=Decimal('149'))
        
        # Act
        order.fill(fill_quantity, fill_price)
        
        # Assert
        assert order.filled_quantity.value == 100
        assert order.status == OrderStatus.FILLED
        assert order.last_fill_price.value == Decimal('149')
        assert order.last_fill_time is not None
    
    def test_cancel_order(self):
        """Test order cancellation."""
        # Arrange
        order = Order(
            symbol=Symbol(value="AAPL"),
            quantity=Quantity(value=100),
            price=Price(value=Decimal('150')),
            order_type=OrderType.LIMIT,
            side=OrderSide.BUY
        )
        
        # Act
        order.cancel()
        
        # Assert
        assert order.status == OrderStatus.CANCELLED
        assert order.cancelled_at is not None
    
    def test_cannot_fill_cancelled_order(self):
        """Test that cancelled orders cannot be filled."""
        # Arrange
        order = Order(
            symbol=Symbol(value="AAPL"),
            quantity=Quantity(value=100),
            price=Price(value=Decimal('150')),
            order_type=OrderType.LIMIT,
            side=OrderSide.BUY
        )
        order.cancel()
        
        fill_quantity = Quantity(value=50)
        fill_price = Price(value=Decimal('149'))
        
        # Act & Assert
        with pytest.raises(ValueError, match="Cannot fill cancelled order"):
            order.fill(fill_quantity, fill_price)
    
    def test_cannot_fill_filled_order(self):
        """Test that filled orders cannot be filled again."""
        # Arrange
        order = Order(
            symbol=Symbol(value="AAPL"),
            quantity=Quantity(value=100),
            price=Price(value=Decimal('150')),
            order_type=OrderType.LIMIT,
            side=OrderSide.BUY
        )
        order.fill(Quantity(value=100), Price(value=Decimal('149')))
        
        fill_quantity = Quantity(value=50)
        fill_price = Price(value=Decimal('149'))
        
        # Act & Assert
        with pytest.raises(ValueError, match="Cannot fill already filled order"):
            order.fill(fill_quantity, fill_price)
    
    def test_cannot_cancel_filled_order(self):
        """Test that filled orders cannot be cancelled."""
        # Arrange
        order = Order(
            symbol=Symbol(value="AAPL"),
            quantity=Quantity(value=100),
            price=Price(value=Decimal('150')),
            order_type=OrderType.LIMIT,
            side=OrderSide.BUY
        )
        order.fill(Quantity(value=100), Price(value=Decimal('149')))
        
        # Act & Assert
        with pytest.raises(ValueError, match="Cannot cancel filled order"):
            order.cancel()
    
    def test_remaining_quantity(self):
        """Test calculating remaining quantity."""
        # Arrange
        order = Order(
            symbol=Symbol(value="AAPL"),
            quantity=Quantity(value=100),
            price=Price(value=Decimal('150')),
            order_type=OrderType.LIMIT,
            side=OrderSide.BUY
        )
        
        # Act
        remaining = order.get_remaining_quantity()
        
        # Assert
        assert remaining.value == 100  # Nothing filled yet
        
        # Fill partially
        order.fill(Quantity(value=30), Price(value=Decimal('149')))
        remaining = order.get_remaining_quantity()
        assert remaining.value == 70  # 100 - 30
    
    def test_order_value(self):
        """Test calculating order value."""
        # Arrange
        order = Order(
            symbol=Symbol(value="AAPL"),
            quantity=Quantity(value=100),
            price=Price(value=Decimal('150')),
            order_type=OrderType.LIMIT,
            side=OrderSide.BUY
        )
        
        # Act
        value = order.get_value()
        
        # Assert
        assert value.value == Decimal('15000')  # 100 * 150
    
    def test_filled_value(self):
        """Test calculating filled value."""
        # Arrange
        order = Order(
            symbol=Symbol(value="AAPL"),
            quantity=Quantity(value=100),
            price=Price(value=Decimal('150')),
            order_type=OrderType.LIMIT,
            side=OrderSide.BUY
        )
        
        # Fill partially
        order.fill(Quantity(value=50), Price(value=Decimal('149')))
        
        # Act
        filled_value = order.get_filled_value()
        
        # Assert
        assert filled_value.value == Decimal('7450')  # 50 * 149
    
    def test_order_is_buy(self):
        """Test checking if order is buy order."""
        # Arrange
        buy_order = Order(
            symbol=Symbol(value="AAPL"),
            quantity=Quantity(value=100),
            price=Price(value=Decimal('150')),
            order_type=OrderType.LIMIT,
            side=OrderSide.BUY
        )
        
        sell_order = Order(
            symbol=Symbol(value="AAPL"),
            quantity=Quantity(value=100),
            price=Price(value=Decimal('150')),
            order_type=OrderType.LIMIT,
            side=OrderSide.SELL
        )
        
        # Act & Assert
        assert buy_order.is_buy() is True
        assert sell_order.is_buy() is False
    
    def test_order_is_sell(self):
        """Test checking if order is sell order."""
        # Arrange
        buy_order = Order(
            symbol=Symbol(value="AAPL"),
            quantity=Quantity(value=100),
            price=Price(value=Decimal('150')),
            order_type=OrderType.LIMIT,
            side=OrderSide.BUY
        )
        
        sell_order = Order(
            symbol=Symbol(value="AAPL"),
            quantity=Quantity(value=100),
            price=Price(value=Decimal('150')),
            order_type=OrderType.LIMIT,
            side=OrderSide.SELL
        )
        
        # Act & Assert
        assert buy_order.is_sell() is False
        assert sell_order.is_sell() is True