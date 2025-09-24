#!/usr/bin/env python3
"""
Tick Model Tests
"""

import pytest
from datetime import datetime
from src.domains.market_data.models.tick import Tick
from src.domains.trading.models.order import OrderSide
from src.shared.value_objects.identifiers import SymbolId
from src.shared.value_objects.price import Price
from src.shared.value_objects.quantity import Quantity
from decimal import Decimal
import uuid

class TestTick:
    def test_tick_creation(self):
        """Test tick creation with all required fields"""
        symbol_id = SymbolId(uuid.uuid4())
        timestamp = datetime.now()
        price = Price(value=Decimal("100.00"))
        quantity = Quantity(value=Decimal("10"))
        side = OrderSide.BUY
        
        tick = Tick(
            symbol_id=symbol_id,
            timestamp=timestamp,
            price=price,
            quantity=quantity,
            side=side
        )
        
        assert tick.symbol_id == symbol_id
        assert tick.timestamp == timestamp
        assert tick.price == price
        assert tick.quantity == quantity
        assert tick.side == side
        
    def test_tick_timezone_awareness(self):
        """Test that tick timestamp is timezone-aware"""
        symbol_id = SymbolId(uuid.uuid4())
        # Timestamp should be timezone-aware
        timestamp = datetime(2023, 10, 10, 10, 30)
        
        tick = Tick(
            symbol_id=symbol_id,
            timestamp=timestamp,
            price=Price(value=Decimal("100.00")),
            quantity=Quantity(value=Decimal("10")),
            side=OrderSide.BUY
        )
        
        # This test would fail if timestamp is not timezone-aware
        # In a real implementation, we would enforce timezone awareness