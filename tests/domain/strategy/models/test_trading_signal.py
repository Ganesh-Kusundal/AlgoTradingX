#!/usr/bin/env python3
"""
Trading Signal Model Tests
"""

import pytest
from datetime import datetime, timezone
from decimal import Decimal
import uuid
from src.domains.strategy.models.trading_signal import TradingSignal, SignalContext
from src.domains.trading.models.order import OrderSide
from src.shared.value_objects.identifiers import SignalId, StrategyId, SymbolId
from src.shared.value_objects.percentage import Percentage

class TestTradingSignal:
    def test_trading_signal_creation(self):
        """Test trading signal creation with all required fields"""
        signal_id = SignalId(uuid.uuid4())
        strategy_id = StrategyId(uuid.uuid4())
        symbol_id = SymbolId(uuid.uuid4())
        confidence = Percentage(value=Decimal("0.85"))
        timestamp = datetime.now(timezone.utc)
        context = SignalContext()
        
        signal = TradingSignal(
            signal_id=signal_id,
            strategy_id=strategy_id,
            symbol_id=symbol_id,
            side=OrderSide.BUY,
            confidence=confidence,
            timestamp=timestamp,
            context=context
        )
        
        assert signal.signal_id == signal_id
        assert signal.strategy_id == strategy_id
        assert signal.symbol_id == symbol_id
        assert signal.side == OrderSide.BUY
        assert signal.confidence.value == Decimal("0.85")
        assert signal.timestamp == timestamp
        assert signal.context == context
        
    def test_signal_context(self):
        """Test signal context creation and usage"""
        context = SignalContext(
            market_regime="bullish",
            volatility_regime="high",
            additional_info={"rsi": 30, "macd": "bullish"}
        )
        
        assert context.market_regime == "bullish"
        assert context.volatility_regime == "high"
        assert context.additional_info["rsi"] == 30
        assert context.additional_info["macd"] == "bullish"
        
    def test_to_order_draft(self):
        """Test converting signal to order draft"""
        signal_id = SignalId(uuid.uuid4())
        strategy_id = StrategyId(uuid.uuid4())
        symbol_id = SymbolId(uuid.uuid4())
        confidence = Percentage(value=Decimal("0.85"))
        timestamp = datetime.now(timezone.utc)
        context = SignalContext()
        
        signal = TradingSignal(
            signal_id=signal_id,
            strategy_id=strategy_id,
            symbol_id=symbol_id,
            side=OrderSide.BUY,
            confidence=confidence,
            timestamp=timestamp,
            context=context
        )
        
        # Convert to order draft with quantity and price
        from src.shared.value_objects.quantity import Quantity
        from src.shared.value_objects.price import Price
        
        quantity = Quantity(value=Decimal("100"))
        price = Price(value=Decimal("100.00"))
        
        order_draft = signal.to_order_draft(quantity, price)
        
        assert order_draft.symbol_id == symbol_id
        assert order_draft.side == OrderSide.BUY
        assert order_draft.quantity == quantity.value
        assert order_draft.price == price.value
        assert order_draft.order_type == "LIMIT"
        assert order_draft.strategy_id == strategy_id
        assert order_draft.signal_id == signal_id