#!/usr/bin/env python3
"""
Position Model Tests
"""

import pytest
from decimal import Decimal
import uuid
from src.domains.portfolio.models.position import Position, RealizationPolicy, FIFOPolicy
from src.shared.value_objects.identifiers import SymbolId
from src.shared.value_objects.money import Money
from src.shared.value_objects.price import Price
from src.shared.value_objects.quantity import Quantity

class TestPosition:
    def test_position_creation(self):
        """Test position creation with all required fields"""
        symbol_id = SymbolId(uuid.uuid4())
        
        position = Position(
            symbol_id=symbol_id,
            quantity=Quantity(value=Decimal("100")),
            average_price=Price(value=Decimal("100.00"))
        )
        
        assert position.symbol_id == symbol_id
        assert position.quantity.value == Decimal("100")
        assert position.average_price.value == Decimal("100.00")
        assert position.realized_pnl.amount == Decimal("0")
        assert isinstance(position.realization_policy, FIFOPolicy)
        
    def test_increase_position(self):
        """Test increasing position size"""
        symbol_id = SymbolId(uuid.uuid4())
        
        position = Position(
            symbol_id=symbol_id,
            quantity=Quantity(value=Decimal("100")),
            average_price=Price(value=Decimal("100.00"))
        )
        
        # Increase position
        additional_qty = Quantity(value=Decimal("50"))
        additional_price = Price(value=Decimal("110.00"))
        position.increase_position(additional_qty, additional_price)
        
        # New average price = (100 * 100 + 50 * 110) / (100 + 50) = 103.33
        expected_avg_price = Decimal("103.33")
        assert position.quantity.value == Decimal("150")
        assert abs(position.average_price.value - expected_avg_price) < Decimal("0.01")
        
    def test_reduce_position(self):
        """Test reducing position size"""
        symbol_id = SymbolId(uuid.uuid4())
        
        position = Position(
            symbol_id=symbol_id,
            quantity=Quantity(value=Decimal("100")),
            average_price=Price(value=Decimal("100.00"))
        )
        
        # Reduce position
        reduce_qty = Quantity(value=Decimal("50"))
        sell_price = Price(value=Decimal("110.00"))
        realized_pnl = position.reduce_position(reduce_qty, sell_price)
        
        # P&L = (110 - 100) * 50 = 500
        assert realized_pnl.amount == Decimal("500")
        assert position.quantity.value == Decimal("50")
        assert position.average_price.value == Decimal("100.00")  # Average price unchanged
        
    def test_market_value(self):
        """Test position market value calculation"""
        symbol_id = SymbolId(uuid.uuid4())
        
        position = Position(
            symbol_id=symbol_id,
            quantity=Quantity(value=Decimal("100")),
            average_price=Price(value=Decimal("100.00"))
        )
        
        current_price = Price(value=Decimal("105.00"))
        market_value = position.market_value(current_price)
        
        # Market value = 100 * 105 = 10500
        assert market_value.amount == Decimal("10500")
        
    def test_is_empty(self):
        """Test checking if position is empty"""
        symbol_id = SymbolId(uuid.uuid4())
        
        # Non-empty position
        position = Position(
            symbol_id=symbol_id,
            quantity=Quantity(value=Decimal("100")),
            average_price=Price(value=Decimal("100.00"))
        )
        assert position.is_empty() == False
        
        # Empty position
        empty_position = Position.empty(symbol_id)
        assert empty_position.is_empty() == True