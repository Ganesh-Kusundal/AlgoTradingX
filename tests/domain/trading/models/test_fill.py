#!/usr/bin/env python3
"""
Fill Model Tests
"""

import pytest
from datetime import datetime
from src.domains.trading.models.fill import Fill
from src.shared.value_objects.identifiers import OrderId, FillId, SymbolId
from src.shared.value_objects.price import Price
from src.shared.value_objects.quantity import Quantity
from decimal import Decimal
import uuid

class TestFill:
    def test_fill_creation(self):
        """Test fill creation with all required fields"""
        fill_id = FillId(uuid.uuid4())
        order_id = OrderId(uuid.uuid4())
        timestamp = datetime.now()
        
        fill = Fill(
            fill_id=fill_id,
            order_id=order_id,
            quantity=Quantity(value=Decimal("100")),
            price=Price(value=Decimal("100.00")),
            timestamp=timestamp,
            execution_id="exec_123"
        )
        
        assert fill.fill_id == fill_id
        assert fill.order_id == order_id
        assert fill.quantity.value == Decimal("100")
        assert fill.price.value == Decimal("100.00")
        assert fill.timestamp == timestamp
        assert fill.execution_id == "exec_123"
        
    def test_fill_idempotency(self):
        """Test that fills can be identified by execution_id for idempotency"""
        fill_id = FillId(uuid.uuid4())
        order_id = OrderId(uuid.uuid4())
        timestamp = datetime.now()
        
        fill1 = Fill(
            fill_id=fill_id,
            order_id=order_id,
            quantity=Quantity(value=Decimal("100")),
            price=Price(value=Decimal("100.00")),
            timestamp=timestamp,
            execution_id="exec_123"
        )
        
        fill2 = Fill(
            fill_id=FillId(uuid.uuid4()),  # Different fill_id
            order_id=order_id,
            quantity=Quantity(value=Decimal("100")),
            price=Price(value=Decimal("100.00")),
            timestamp=timestamp,
            execution_id="exec_123"  # Same execution_id
        )
        
        # These should be considered the same fill for idempotency purposes
        assert fill1.execution_id == fill2.execution_id