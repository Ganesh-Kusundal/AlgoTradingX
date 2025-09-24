#!/usr/bin/env python3
"""
Order Model Tests
"""

import pytest
from datetime import datetime
from src.domains.trading.models.order import Order, OrderState, OrderType, OrderSide
from src.domains.trading.models.fill import Fill
from src.shared.value_objects.identifiers import OrderId, SymbolId, FillId
from src.shared.value_objects.price import Price
from src.shared.value_objects.quantity import Quantity
from decimal import Decimal
import uuid

class TestOrder:
    def test_order_creation(self):
        """Test order creation with all required fields"""
        order_id = OrderId(uuid.uuid4())
        symbol_id = SymbolId(uuid.uuid4())
        
        order = Order(
            order_id=order_id,
            symbol_id=symbol_id,
            side=OrderSide.BUY,
            quantity=Quantity(value=Decimal("100")),
            price=Price(value=Decimal("100.00")),
            order_type=OrderType.LIMIT
        )
        
        assert order.order_id == order_id
        assert order.symbol_id == symbol_id
        assert order.side == OrderSide.BUY
        assert order.quantity.value == Decimal("100")
        assert order.price.value == Decimal("100.00")
        assert order.order_type == OrderType.LIMIT
        assert order.state == OrderState.NEW
        assert order.filled_quantity.value == Decimal("0")
        assert order.average_fill_price is None
        assert len(order.risk_approvals) == 0
        
    def test_apply_fill_partial(self):
        """Test applying partial fill to order"""
        order_id = OrderId(uuid.uuid4())
        symbol_id = SymbolId(uuid.uuid4())
        
        order = Order(
            order_id=order_id,
            symbol_id=symbol_id,
            side=OrderSide.BUY,
            quantity=Quantity(value=Decimal("100")),
            price=Price(value=Decimal("100.00")),
            order_type=OrderType.LIMIT
        )
        
        fill = Fill(
            fill_id=FillId(uuid.uuid4()),
            order_id=order_id,
            quantity=Quantity(value=Decimal("50")),
            price=Price(value=Decimal("100.00")),
            timestamp=datetime.now(),
            execution_id="exec_123"
        )
        
        order.apply_fill(fill)
        
        assert order.state == OrderState.PARTIALLY_FILLED
        assert order.filled_quantity.value == Decimal("50")
        assert order.average_fill_price.value == Decimal("100.00")
        
    def test_apply_fill_complete(self):
        """Test applying complete fill to order"""
        order_id = OrderId(uuid.uuid4())
        symbol_id = SymbolId(uuid.uuid4())
        
        order = Order(
            order_id=order_id,
            symbol_id=symbol_id,
            side=OrderSide.BUY,
            quantity=Quantity(value=Decimal("100")),
            price=Price(value=Decimal("100.00")),
            order_type=OrderType.LIMIT
        )
        
        fill = Fill(
            fill_id=FillId(uuid.uuid4()),
            order_id=order_id,
            quantity=Quantity(value=Decimal("100")),
            price=Price(value=Decimal("100.00")),
            timestamp=datetime.now(),
            execution_id="exec_123"
        )
        
        order.apply_fill(fill)
        
        assert order.state == OrderState.FILLED
        assert order.filled_quantity.value == Decimal("100")
        assert order.average_fill_price.value == Decimal("100.00")
        
    def test_can_cancel_new_order(self):
        """Test that new orders can be cancelled"""
        order_id = OrderId(uuid.uuid4())
        symbol_id = SymbolId(uuid.uuid4())
        
        order = Order(
            order_id=order_id,
            symbol_id=symbol_id,
            side=OrderSide.BUY,
            quantity=Quantity(value=Decimal("100")),
            price=Price(value=Decimal("100.00")),
            order_type=OrderType.LIMIT
        )
        
        assert order.can_cancel() == True
        
    def test_can_cancel_acknowledged_order(self):
        """Test that acknowledged orders can be cancelled"""
        order_id = OrderId(uuid.uuid4())
        symbol_id = SymbolId(uuid.uuid4())
        
        order = Order(
            order_id=order_id,
            symbol_id=symbol_id,
            side=OrderSide.BUY,
            quantity=Quantity(value=Decimal("100")),
            price=Price(value=Decimal("100.00")),
            order_type=OrderType.LIMIT
        )
        
        # Simulate order acknowledgment
        order.state = OrderState.ACKNOWLEDGED
        
        assert order.can_cancel() == True
        
    def test_requires_risk_approval(self):
        """Test that orders require risk approval"""
        order_id = OrderId(uuid.uuid4())
        symbol_id = SymbolId(uuid.uuid4())
        
        order = Order(
            order_id=order_id,
            symbol_id=symbol_id,
            side=OrderSide.BUY,
            quantity=Quantity(value=Decimal("100")),
            price=Price(value=Decimal("100.00")),
            order_type=OrderType.LIMIT
        )
        
        assert order.requires_risk_approval() == True
        
        # Add risk approval
        order.risk_approvals.add("approval_123")
        assert order.requires_risk_approval() == False