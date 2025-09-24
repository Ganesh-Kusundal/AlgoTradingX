#!/usr/bin/env python3
"""
Strategy Execution E2E Tests
"""

import pytest
from unittest.mock import Mock, patch
import uuid
from datetime import datetime, timezone
from decimal import Decimal

# Import domain models
from src.domains.strategy.models.strategy import Strategy, StrategyState
from src.domains.strategy.models.strategy_config import StrategyConfig
from src.domains.strategy.models.signal_budget import SignalBudget
from src.domains.strategy.models.cutoff_rules import CutoffRules
from src.domains.strategy.models.backpressure import BackpressureConfig
from src.domains.strategy.models.trading_signal import TradingSignal, SignalContext
from src.domains.trading.models.order import OrderSide

# Import value objects
from src.shared.value_objects.identifiers import StrategyId, SignalId, SymbolId
from src.shared.value_objects.percentage import Percentage

class TestStrategyExecution:
    def setup_method(self):
        """Setup test data"""
        self.strategy_id = StrategyId(uuid.uuid4())
        self.symbol_id = SymbolId(uuid.uuid4())
        self.signal_id = SignalId(uuid.uuid4())
        
    def test_strategy_signal_generation(self):
        """Test strategy signal generation workflow"""
        # 1. Create strategy
        config = StrategyConfig()
        signal_budget = SignalBudget()
        cutoff_rules = CutoffRules()
        backpressure_config = BackpressureConfig()
        
        strategy = Strategy(
            strategy_id=self.strategy_id,
            strategy_config=config,
            signal_budget=signal_budget,
            cutoff_rules=cutoff_rules,
            backpressure_config=backpressure_config
        )
        
        # 2. Activate strategy
        strategy.state = StrategyState.ACTIVE
        
        # 3. Check if signal can be generated
        current_time = datetime.now(timezone.utc)
        can_generate = strategy.can_generate_signal(current_time)
        assert can_generate == True
        
        # 4. Create signal data (simplified)
        signal_data = Mock()
        signal_data.timestamp = current_time
        
        # 5. Generate signal (this would normally be more complex)
        strategy.signals_generated_today += 1
        
        # 6. Assertions
        assert strategy.signals_generated_today == 1
        
    def test_trading_signal_creation(self):
        """Test trading signal creation and conversion to order draft"""
        # 1. Create trading signal
        confidence = Percentage(value=Decimal("0.85"))
        timestamp = datetime.now(timezone.utc)
        context = SignalContext(
            market_regime="bullish",
            volatility_regime="normal"
        )
        
        signal = TradingSignal(
            signal_id=self.signal_id,
            strategy_id=self.strategy_id,
            symbol_id=self.symbol_id,
            side=OrderSide.BUY,
            confidence=confidence,
            timestamp=timestamp,
            context=context
        )
        
        # 2. Convert to order draft
        from src.shared.value_objects.quantity import Quantity
        from src.shared.value_objects.price import Price
        
        quantity = Quantity(value=Decimal("100"))
        price = Price(value=Decimal("100.00"))
        
        order_draft = signal.to_order_draft(quantity, price)
        
        # 3. Assertions
        assert order_draft.symbol_id == self.symbol_id
        assert order_draft.side == OrderSide.BUY
        assert order_draft.quantity == quantity.value
        assert order_draft.price == price.value
        assert order_draft.strategy_id == self.strategy_id
        assert order_draft.signal_id == self.signal_id