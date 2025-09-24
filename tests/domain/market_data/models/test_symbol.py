#!/usr/bin/env python3
"""
Symbol Model Tests
"""

import pytest
from datetime import datetime
from zoneinfo import ZoneInfo
from src.domains.market_data.models.symbol import Symbol, TradingStatus
from src.domains.market_data.models.session_calendar import SessionCalendar
from src.shared.value_objects.identifiers import SymbolId
from src.shared.value_objects.price import Price
from src.shared.value_objects.quantity import Quantity
from decimal import Decimal
import uuid

class TestSymbol:
    def test_symbol_creation(self):
        """Test symbol creation with all required fields"""
        symbol_id = SymbolId(uuid.uuid4())
        session_calendar = SessionCalendar()
        
        symbol = Symbol(
            symbol_id=symbol_id,
            exchange_symbol="RELIANCE-EQ",
            lot_size=1,
            tick_size=Decimal("0.05"),
            trading_status=TradingStatus.ACTIVE,
            session_calendar=session_calendar
        )
        
        assert symbol.symbol_id == symbol_id
        assert symbol.exchange_symbol == "RELIANCE-EQ"
        assert symbol.lot_size == 1
        assert symbol.tick_size == Decimal("0.05")
        assert symbol.trading_status == TradingStatus.ACTIVE
        assert symbol.session_calendar == session_calendar
        
    def test_validate_price_valid(self):
        """Test price validation with valid price"""
        symbol_id = SymbolId(uuid.uuid4())
        session_calendar = SessionCalendar()
        
        symbol = Symbol(
            symbol_id=symbol_id,
            exchange_symbol="RELIANCE-EQ",
            lot_size=1,
            tick_size=Decimal("0.05"),
            trading_status=TradingStatus.ACTIVE,
            session_calendar=session_calendar
        )
        
        valid_price = Price(value=Decimal("100.00"))
        assert symbol.validate_price(valid_price) == True
        
    def test_validate_price_invalid(self):
        """Test price validation with invalid price"""
        symbol_id = SymbolId(uuid.uuid4())
        session_calendar = SessionCalendar()
        
        symbol = Symbol(
            symbol_id=symbol_id,
            exchange_symbol="RELIANCE-EQ",
            lot_size=1,
            tick_size=Decimal("0.05"),
            trading_status=TradingStatus.ACTIVE,
            session_calendar=session_calendar
        )
        
        invalid_price = Price(value=Decimal("100.01"))  # Not multiple of 0.05
        assert symbol.validate_price(invalid_price) == False
        
    def test_validate_quantity_valid(self):
        """Test quantity validation with valid quantity"""
        symbol_id = SymbolId(uuid.uuid4())
        session_calendar = SessionCalendar()
        
        symbol = Symbol(
            symbol_id=symbol_id,
            exchange_symbol="RELIANCE-EQ",
            lot_size=5,  # Lot size of 5
            tick_size=Decimal("0.05"),
            trading_status=TradingStatus.ACTIVE,
            session_calendar=session_calendar
        )
        
        valid_quantity = Quantity(value=Decimal("10"))  # Multiple of 5
        assert symbol.validate_quantity(valid_quantity) == True
        
    def test_validate_quantity_invalid(self):
        """Test quantity validation with invalid quantity"""
        symbol_id = SymbolId(uuid.uuid4())
        session_calendar = SessionCalendar()
        
        symbol = Symbol(
            symbol_id=symbol_id,
            exchange_symbol="RELIANCE-EQ",
            lot_size=5,  # Lot size of 5
            tick_size=Decimal("0.05"),
            trading_status=TradingStatus.ACTIVE,
            session_calendar=session_calendar
        )
        
        invalid_quantity = Quantity(value=Decimal("7"))  # Not multiple of 5
        assert symbol.validate_quantity(invalid_quantity) == False
        
    def test_is_trading_session(self):
        """Test trading session validation"""
        symbol_id = SymbolId(uuid.uuid4())
        session_calendar = SessionCalendar()
        
        symbol = Symbol(
            symbol_id=symbol_id,
            exchange_symbol="RELIANCE-EQ",
            lot_size=1,
            tick_size=Decimal("0.05"),
            trading_status=TradingStatus.ACTIVE,
            session_calendar=session_calendar
        )
        
        # Test during market hours
        market_time = datetime(2023, 10, 10, 10, 30, tzinfo=ZoneInfo("Asia/Kolkata"))
        assert symbol.is_trading_session(market_time) == True
        
        # Test outside market hours
        non_market_time = datetime(2023, 10, 10, 16, 0, tzinfo=ZoneInfo("Asia/Kolkata"))
        assert symbol.is_trading_session(non_market_time) == False