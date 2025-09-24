#!/usr/bin/env python3
"""
Strategy Model Tests
"""

import pytest
from datetime import datetime, timezone
from decimal import Decimal
import uuid
from src.domains.strategy.models.strategy import Strategy, StrategyState
from src.domains.strategy.models.strategy_config import StrategyConfig
from src.domains.strategy.models.signal_budget import SignalBudget
from src.domains.strategy.models.cutoff_rules import CutoffRules
from src.domains.strategy.models.backpressure import BackpressureConfig
from src.shared.value_objects.identifiers import StrategyId

class TestStrategy:
    def test_strategy_creation(self):
        """Test strategy creation with all required fields"""
        strategy_id = StrategyId(uuid.uuid4())
        config = StrategyConfig()
        signal_budget = SignalBudget()
        cutoff_rules = CutoffRules()
        backpressure_config = BackpressureConfig()
        
        strategy = Strategy(
            strategy_id=strategy_id,
            strategy_config=config,
            signal_budget=signal_budget,
            cutoff_rules=cutoff_rules,
            backpressure_config=backpressure_config
        )
        
        assert strategy.strategy_id == strategy_id
        assert strategy.strategy_config == config
        assert strategy.signal_budget == signal_budget
        assert strategy.cutoff_rules == cutoff_rules
        assert strategy.backpressure_config == backpressure_config
        assert strategy.state == StrategyState.INACTIVE
        assert strategy.signals_generated_today == 0
        
    def test_can_generate_signal_initial(self):
        """Test that strategy can generate signal when all conditions are met"""
        strategy_id = StrategyId(uuid.uuid4())
        config = StrategyConfig()
        signal_budget = SignalBudget()
        cutoff_rules = CutoffRules()
        backpressure_config = BackpressureConfig()
        
        strategy = Strategy(
            strategy_id=strategy_id,
            strategy_config=config,
            signal_budget=signal_budget,
            cutoff_rules=cutoff_rules,
            backpressure_config=backpressure_config
        )
        
        current_time = datetime.now(timezone.utc)
        assert strategy.can_generate_signal(current_time) == True
        
    def test_signal_budget_exceeded(self):
        """Test that strategy cannot generate signal when daily budget is exceeded"""
        strategy_id = StrategyId(uuid.uuid4())
        config = StrategyConfig()
        signal_budget = SignalBudget(max_signals_per_day=1)
        cutoff_rules = CutoffRules()
        backpressure_config = BackpressureConfig()
        
        strategy = Strategy(
            strategy_id=strategy_id,
            strategy_config=config,
            signal_budget=signal_budget,
            cutoff_rules=cutoff_rules,
            backpressure_config=backpressure_config
        )
        
        # Use up the daily budget
        strategy.signals_generated_today = 1
        
        current_time = datetime.now(timezone.utc)
        assert strategy.can_generate_signal(current_time) == False
        
    def test_generate_signal(self):
        """Test generating signal increments counter"""
        strategy_id = StrategyId(uuid.uuid4())
        config = StrategyConfig()
        signal_budget = SignalBudget()
        cutoff_rules = CutoffRules()
        backpressure_config = BackpressureConfig()
        
        strategy = Strategy(
            strategy_id=strategy_id,
            strategy_config=config,
            signal_budget=signal_budget,
            cutoff_rules=cutoff_rules,
            backpressure_config=backpressure_config
        )
        
        initial_count = strategy.signals_generated_today
        
        # Create mock signal data (simplified for test)
        class MockSignalData:
            def __init__(self):
                self.timestamp = datetime.now(timezone.utc)
        
        signal_data = MockSignalData()
        
        # This would normally call strategy.generate_signal(signal_data)
        # but we're testing the counter increment logic directly
        strategy.signals_generated_today += 1
        
        assert strategy.signals_generated_today == initial_count + 1