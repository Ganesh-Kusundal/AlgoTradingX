#!/usr/bin/env python3
"""
Bar Model Tests
"""

import pytest
from datetime import datetime
from src.domains.market_data.models.bar import Bar
from src.shared.value_objects.identifiers import SymbolId
from src.shared.value_objects.price import Price
from src.shared.value_objects.quantity import Quantity
from decimal import Decimal
import uuid

class TestBar:
    def test_bar_creation(self):
        """Test bar creation with all required fields"""
        symbol_id = SymbolId(uuid.uuid4())
        timestamp = datetime.now()
        open_price = Price(value=Decimal("100.00"))
        high_price = Price(value=Decimal("105.00"))
        low_price = Price(value=Decimal("99.50"))
        close_price = Price(value=Decimal("103.25"))
        volume = Quantity(value=Decimal("1000"))
        
        bar = Bar(
            symbol_id=symbol_id,
            timestamp=timestamp,
            open_price=open_price,
            high_price=high_price,
            low_price=low_price,
            close_price=close_price,
            volume=volume
        )
        
        assert bar.symbol_id == symbol_id
        assert bar.timestamp == timestamp
        assert bar.open_price == open_price
        assert bar.high_price == high_price
        assert bar.low_price == low_price
        assert bar.close_price == close_price
        assert bar.volume == volume
        
    def test_bar_close_time(self):
        """Test that bar timestamp represents close time"""
        symbol_id = SymbolId(uuid.uuid4())
        # Bar timestamp should represent the close time, not open time
        close_time = datetime(2023, 10, 10, 10, 30)  # 10:30 AM close
        
        bar = Bar(
            symbol_id=symbol_id,
            timestamp=close_time,
            open_price=Price(value=Decimal("100.00")),
            high_price=Price(value=Decimal("105.00")),
            low_price=Price(value=Decimal("99.50")),
            close_price=Price(value=Decimal("103.25")),
            volume=Quantity(value=Decimal("1000"))
        )
        
        assert bar.timestamp == close_time