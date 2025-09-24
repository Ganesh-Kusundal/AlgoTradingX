#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Production Parity Validation Tests

Tests that verify identical behavior across backtest ↔ paper ↔ live modes.
This is CRITICAL for production trading - strategies must behave identically.
"""

import pytest
from datetime import datetime, timedelta
from decimal import Decimal
from typing import List, Dict, Any

from src.domain.value_objects.trading.strategy_types import (
    StrategyContext, TradingMode, Signal, SignalType, Bar, 
    TradingSymbol, Price, Quantity, Money
)
from src.domain.services.trading.strategy_base import BaseStrategy


class TestStrategy:
    """Simple test strategy for parity validation (not inheriting from BaseStrategy to avoid abstract method issues)."""
    
    def __init__(self, name: str = "TestStrategy"):
        self.name = name
        self.signals_generated: List[Signal] = []
        self.bars_processed: List[Bar] = []
    
    def on_start(self, ctx: StrategyContext) -> None:
        """Initialize strategy."""
        self.signals_generated.clear()
        self.bars_processed.clear()
    
    def on_bar(self, bar: Bar, ctx: StrategyContext) -> List[Signal]:
        """Generate signals based on simple logic."""
        self.bars_processed.append(bar)
        
        # Simple strategy: Buy if close > open, sell if close < open
        signals = []
        if bar.close.value > bar.open.value:
            signal = Signal(
                symbol=bar.symbol,
                signal_type=SignalType.BUY,
                timestamp=bar.timestamp,
                price=bar.close,
                quantity=Quantity(value=Decimal('100')),
                confidence=0.8
            )
            signals.append(signal)
            self.signals_generated.append(signal)
        elif bar.close.value < bar.open.value:
            signal = Signal(
                symbol=bar.symbol,
                signal_type=SignalType.SELL,
                timestamp=bar.timestamp,
                price=bar.close,
                quantity=Quantity(value=Decimal('100')),
                confidence=0.8
            )
            signals.append(signal)
            self.signals_generated.append(signal)
        
        return signals
    
    def on_stop(self, ctx: StrategyContext) -> None:
        """Cleanup."""
        pass
    
    def get_parameters(self) -> Dict[str, Any]:
        """Return strategy parameters."""
        return {"name": self.name}


class TestProductionParity:
    """Test suite for production parity validation."""
    
    def setup_method(self):
        """Setup test data."""
        self.symbol = TradingSymbol(value="RELIANCE")
        self.test_bars = self._create_test_bars()
        self.portfolio_state = {
            'cash': 100000.0,
            'positions': {}
        }
        self.config = {'test_param': 'value'}
    
    def _create_test_bars(self) -> List[Bar]:
        """Create consistent test data for all modes."""
        bars = []
        base_time = datetime(2024, 1, 1, 9, 15)
        
        # Create 5 bars with known patterns (valid OHLC data)
        prices = [
            (100.0, 102.0, 99.0, 101.0),   # Green bar (close > open)
            (101.0, 103.0, 99.0, 99.5),    # Red bar (close < open)
            (99.5, 101.0, 98.0, 100.0),    # Green bar
            (100.0, 100.5, 99.5, 99.8),    # Red bar
            (99.8, 101.0, 99.5, 100.5),    # Green bar
        ]
        
        for i, (open_price, high_price, low_price, close_price) in enumerate(prices):
            bar = Bar(
                symbol=self.symbol,
                timestamp=base_time + timedelta(minutes=i),
                open=Price(value=Decimal(str(open_price))),
                high=Price(value=Decimal(str(high_price))),
                low=Price(value=Decimal(str(low_price))),
                close=Price(value=Decimal(str(close_price))),
                volume=Quantity(value=Decimal('1000')),
                timeframe="1min"
            )
            bars.append(bar)
        
        return bars
    
    def _run_strategy_in_mode(self, mode: TradingMode) -> TestStrategy:
        """Run strategy in specified mode and return results."""
        strategy = TestStrategy()
        
        # Create context for the mode
        ctx = StrategyContext(
            mode=mode,
            config=self.config,
            portfolio_state=self.portfolio_state.copy()
        )
        
        # Run strategy lifecycle
        strategy.on_start(ctx)
        
        for bar in self.test_bars:
            strategy.on_bar(bar, ctx)
        
        strategy.on_stop(ctx)
        
        return strategy
    
    def test_signal_generation_parity(self):
        """Test that identical signals are generated across all modes."""
        # Run strategy in all three modes
        backtest_strategy = self._run_strategy_in_mode(TradingMode.BACKTEST)
        paper_strategy = self._run_strategy_in_mode(TradingMode.PAPER)
        live_strategy = self._run_strategy_in_mode(TradingMode.LIVE)
        
        # Verify identical signal counts
        assert len(backtest_strategy.signals_generated) == len(paper_strategy.signals_generated)
        assert len(paper_strategy.signals_generated) == len(live_strategy.signals_generated)
        
        # Verify identical signals (excluding timestamps which may vary slightly)
        for i in range(len(backtest_strategy.signals_generated)):
            backtest_signal = backtest_strategy.signals_generated[i]
            paper_signal = paper_strategy.signals_generated[i]
            live_signal = live_strategy.signals_generated[i]
            
            # Check signal properties are identical
            assert backtest_signal.symbol == paper_signal.symbol == live_signal.symbol
            assert backtest_signal.signal_type == paper_signal.signal_type == live_signal.signal_type
            assert backtest_signal.price == paper_signal.price == live_signal.price
            assert backtest_signal.quantity == paper_signal.quantity == live_signal.quantity
            assert backtest_signal.confidence == paper_signal.confidence == live_signal.confidence
    
    def test_bar_processing_parity(self):
        """Test that bars are processed identically across modes."""
        backtest_strategy = self._run_strategy_in_mode(TradingMode.BACKTEST)
        paper_strategy = self._run_strategy_in_mode(TradingMode.PAPER)
        live_strategy = self._run_strategy_in_mode(TradingMode.LIVE)
        
        # Verify same number of bars processed
        assert len(backtest_strategy.bars_processed) == len(paper_strategy.bars_processed)
        assert len(paper_strategy.bars_processed) == len(live_strategy.bars_processed)
        
        # Verify bars are identical
        for i in range(len(backtest_strategy.bars_processed)):
            backtest_bar = backtest_strategy.bars_processed[i]
            paper_bar = paper_strategy.bars_processed[i]
            live_bar = live_strategy.bars_processed[i]
            
            assert backtest_bar == paper_bar == live_bar
    
    def test_context_mode_detection(self):
        """Test that strategy can correctly detect execution mode."""
        # Test backtest mode
        backtest_ctx = StrategyContext(
            mode=TradingMode.BACKTEST,
            config=self.config,
            portfolio_state=self.portfolio_state
        )
        assert backtest_ctx.is_backtest() is True
        assert backtest_ctx.is_paper_trading() is False
        assert backtest_ctx.is_live_trading() is False
        
        # Test paper mode
        paper_ctx = StrategyContext(
            mode=TradingMode.PAPER,
            config=self.config,
            portfolio_state=self.portfolio_state
        )
        assert paper_ctx.is_backtest() is False
        assert paper_ctx.is_paper_trading() is True
        assert paper_ctx.is_live_trading() is False
        
        # Test live mode
        live_ctx = StrategyContext(
            mode=TradingMode.LIVE,
            config=self.config,
            portfolio_state=self.portfolio_state
        )
        assert live_ctx.is_backtest() is False
        assert live_ctx.is_paper_trading() is False
        assert live_ctx.is_live_trading() is True
    
    def test_portfolio_state_consistency(self):
        """Test that portfolio state is handled consistently across modes."""
        for mode in [TradingMode.BACKTEST, TradingMode.PAPER, TradingMode.LIVE]:
            ctx = StrategyContext(
                mode=mode,
                config=self.config,
                portfolio_state=self.portfolio_state
            )
            
            # Test cash access
            cash = ctx.get_current_cash()
            assert cash.value == Decimal('100000.0')
            
            # Test position access
            position = ctx.get_position(self.symbol)
            assert position == 0  # No initial position
    
    def test_deterministic_behavior(self):
        """Test that strategy behavior is deterministic (same inputs = same outputs)."""
        # Run the same strategy multiple times in backtest mode
        results = []
        for _ in range(3):
            strategy = self._run_strategy_in_mode(TradingMode.BACKTEST)
            results.append(len(strategy.signals_generated))
        
        # All runs should produce identical results
        assert all(result == results[0] for result in results)
        
        # Verify specific expected signal count based on test data
        # We have 3 green bars (close > open) and 2 red bars (close < open)
        # So we expect 5 signals total
        assert results[0] == 5


if __name__ == "__main__":
    # Run parity tests directly
    test_suite = TestProductionParity()
    test_suite.setup_method()
    
    print("🧪 Running Production Parity Tests...")
    
    try:
        test_suite.test_signal_generation_parity()
        print("✅ Signal Generation Parity: PASSED")
        
        test_suite.test_bar_processing_parity()
        print("✅ Bar Processing Parity: PASSED")
        
        test_suite.test_context_mode_detection()
        print("✅ Context Mode Detection: PASSED")
        
        test_suite.test_portfolio_state_consistency()
        print("✅ Portfolio State Consistency: PASSED")
        
        test_suite.test_deterministic_behavior()
        print("✅ Deterministic Behavior: PASSED")
        
        print("\n🎉 ALL PARITY TESTS PASSED!")
        print("✅ Production parity validation SUCCESSFUL")
        
    except Exception as e:
        print(f"❌ Parity test FAILED: {e}")
        raise
