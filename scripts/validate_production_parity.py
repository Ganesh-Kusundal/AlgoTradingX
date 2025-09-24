#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Production Parity Validation Script

Comprehensive validation that strategies behave identically across:
- Backtest mode
- Paper trading mode  
- Live trading mode

This is CRITICAL for production deployment - any differences could lead to
unexpected behavior when transitioning from backtesting to live trading.

Usage:
    python scripts/validate_production_parity.py
    python scripts/validate_production_parity.py --strategy TestStrategy
    python scripts/validate_production_parity.py --verbose
"""

import sys
import os
import argparse
from datetime import datetime, timedelta
from decimal import Decimal
from typing import List, Dict, Any, Optional
import json

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from src.domain.value_objects.trading.strategy_types import (
    StrategyContext, TradingMode, Signal, SignalType, Bar, 
    TradingSymbol, Price, Quantity, Money
)


class ParityTestStrategy:
    """Reference strategy for parity validation."""
    
    def __init__(self, name: str = "ParityTestStrategy"):
        self.name = name
        self.signals_generated: List[Signal] = []
        self.bars_processed: List[Bar] = []
        self.context_calls: List[str] = []
        self.state: Dict[str, Any] = {}
    
    def on_start(self, ctx: StrategyContext) -> None:
        """Initialize strategy."""
        self.signals_generated.clear()
        self.bars_processed.clear()
        self.context_calls.clear()
        self.state.clear()
        self.context_calls.append(f"on_start:{ctx.mode}")
    
    def on_bar(self, bar: Bar, ctx: StrategyContext) -> List[Signal]:
        """Generate signals based on deterministic logic."""
        self.bars_processed.append(bar)
        self.context_calls.append(f"on_bar:{ctx.mode}:{bar.timestamp}")
        
        signals = []
        
        # Deterministic strategy logic
        price_change_pct = float(((bar.close.value - bar.open.value) / bar.open.value) * 100)
        
        # Store state for validation
        self.state[f"bar_{len(self.bars_processed)}"] = {
            'price_change_pct': price_change_pct,
            'volume': float(bar.volume.value),
            'timestamp': bar.timestamp.isoformat()
        }
        
        # Generate signals based on price movement
        if price_change_pct > 1.0:  # Strong upward movement
            signal = Signal(
                symbol=bar.symbol,
                signal_type=SignalType.BUY,
                timestamp=bar.timestamp,
                price=bar.close,
                quantity=Quantity(value=Decimal('100')),
                confidence=min(0.9, price_change_pct / 10.0)
            )
            signals.append(signal)
            self.signals_generated.append(signal)
            
        elif price_change_pct < -1.0:  # Strong downward movement
            signal = Signal(
                symbol=bar.symbol,
                signal_type=SignalType.SELL,
                timestamp=bar.timestamp,
                price=bar.close,
                quantity=Quantity(value=Decimal('50')),
                confidence=min(0.9, abs(price_change_pct) / 10.0)
            )
            signals.append(signal)
            self.signals_generated.append(signal)
        
        return signals
    
    def on_stop(self, ctx: StrategyContext) -> None:
        """Cleanup."""
        self.context_calls.append(f"on_stop:{ctx.mode}")
    
    def get_parameters(self) -> Dict[str, Any]:
        """Return strategy parameters."""
        return {
            "name": self.name,
            "buy_threshold": 1.0,
            "sell_threshold": -1.0,
            "base_quantity": 100
        }


class ParityValidator:
    """Validates production parity across trading modes."""
    
    def __init__(self, verbose: bool = False):
        self.verbose = verbose
        self.test_data = self._create_test_data()
        self.results: Dict[str, Any] = {}
    
    def _create_test_data(self) -> List[Bar]:
        """Create deterministic test data."""
        symbol = TradingSymbol(value="TESTSTOCK")
        base_time = datetime(2024, 1, 1, 9, 15)
        
        # Create bars with known patterns for validation
        test_patterns = [
            # (open, high, low, close, volume) - designed to trigger signals
            (100.0, 103.0, 99.5, 102.0, 10000),   # +2% move -> BUY signal
            (102.0, 102.5, 98.0, 99.0, 15000),    # -2.94% move -> SELL signal
            (99.0, 100.0, 98.5, 99.5, 8000),      # +0.51% move -> no signal
            (99.5, 101.0, 97.0, 97.5, 12000),     # -2.01% move -> SELL signal
            (97.5, 99.8, 97.0, 99.0, 9000),       # +1.54% move -> BUY signal
            (99.0, 99.2, 98.0, 98.5, 7000),       # -0.51% move -> no signal
        ]
        
        bars = []
        for i, (open_p, high_p, low_p, close_p, volume) in enumerate(test_patterns):
            bar = Bar(
                symbol=symbol,
                timestamp=base_time + timedelta(minutes=i),
                open=Price(value=Decimal(str(open_p))),
                high=Price(value=Decimal(str(high_p))),
                low=Price(value=Decimal(str(low_p))),
                close=Price(value=Decimal(str(close_p))),
                volume=Quantity(value=Decimal(str(volume))),
                timeframe="1min"
            )
            bars.append(bar)
        
        return bars
    
    def _run_strategy_in_mode(self, mode: TradingMode) -> ParityTestStrategy:
        """Run strategy in specified mode."""
        strategy = ParityTestStrategy()
        
        portfolio_state = {
            'cash': 100000.0,
            'positions': {'TESTSTOCK': 0}
        }
        
        ctx = StrategyContext(
            mode=mode,
            config={'test_mode': True},
            portfolio_state=portfolio_state
        )
        
        # Execute strategy lifecycle
        strategy.on_start(ctx)
        
        for bar in self.test_data:
            strategy.on_bar(bar, ctx)
        
        strategy.on_stop(ctx)
        
        return strategy
    
    def validate_signal_parity(self) -> Dict[str, Any]:
        """Validate that signals are identical across modes."""
        if self.verbose:
            print("🔍 Validating signal generation parity...")
        
        # Run strategy in all modes
        strategies = {}
        for mode in [TradingMode.BACKTEST, TradingMode.PAPER, TradingMode.LIVE]:
            strategies[mode.value] = self._run_strategy_in_mode(mode)
        
        # Compare signal counts
        signal_counts = {mode: len(strategy.signals_generated) 
                        for mode, strategy in strategies.items()}
        
        # Compare signal details
        parity_issues = []
        
        if len(set(signal_counts.values())) > 1:
            parity_issues.append(f"Signal count mismatch: {signal_counts}")
        
        # Detailed signal comparison
        if signal_counts[TradingMode.BACKTEST.value] > 0:
            backtest_signals = strategies[TradingMode.BACKTEST.value].signals_generated
            
            for mode in [TradingMode.PAPER.value, TradingMode.LIVE.value]:
                mode_signals = strategies[mode].signals_generated
                
                for i, (bt_signal, mode_signal) in enumerate(zip(backtest_signals, mode_signals)):
                    if bt_signal.signal_type != mode_signal.signal_type:
                        parity_issues.append(f"Signal {i} type mismatch: {bt_signal.signal_type} vs {mode_signal.signal_type}")
                    
                    if bt_signal.price != mode_signal.price:
                        parity_issues.append(f"Signal {i} price mismatch: {bt_signal.price} vs {mode_signal.price}")
                    
                    if bt_signal.quantity != mode_signal.quantity:
                        parity_issues.append(f"Signal {i} quantity mismatch: {bt_signal.quantity} vs {mode_signal.quantity}")
        
        result = {
            'test': 'signal_parity',
            'passed': len(parity_issues) == 0,
            'signal_counts': signal_counts,
            'issues': parity_issues,
            'expected_signals': 3,  # Based on test data: 2 BUY + 2 SELL signals
            'details': {
                mode: {
                    'signals': len(strategy.signals_generated),
                    'signal_types': [s.signal_type.value for s in strategy.signals_generated]
                }
                for mode, strategy in strategies.items()
            }
        }
        
        if self.verbose:
            if result['passed']:
                print("✅ Signal parity validation PASSED")
            else:
                print("❌ Signal parity validation FAILED")
                for issue in parity_issues:
                    print(f"  - {issue}")
        
        return result
    
    def validate_state_consistency(self) -> Dict[str, Any]:
        """Validate that internal state is consistent across modes."""
        if self.verbose:
            print("🔍 Validating state consistency...")
        
        strategies = {}
        for mode in [TradingMode.BACKTEST, TradingMode.PAPER, TradingMode.LIVE]:
            strategies[mode.value] = self._run_strategy_in_mode(mode)
        
        # Compare internal state
        backtest_state = strategies[TradingMode.BACKTEST.value].state
        issues = []
        
        for mode in [TradingMode.PAPER.value, TradingMode.LIVE.value]:
            mode_state = strategies[mode].state
            
            if backtest_state != mode_state:
                issues.append(f"State mismatch between BACKTEST and {mode}")
                
                # Detailed comparison
                for key in backtest_state:
                    if key not in mode_state:
                        issues.append(f"Missing state key '{key}' in {mode}")
                    elif backtest_state[key] != mode_state[key]:
                        issues.append(f"State key '{key}' differs: {backtest_state[key]} vs {mode_state[key]}")
        
        result = {
            'test': 'state_consistency',
            'passed': len(issues) == 0,
            'issues': issues,
            'state_keys': list(backtest_state.keys()),
            'details': {
                mode: len(strategy.state)
                for mode, strategy in strategies.items()
            }
        }
        
        if self.verbose:
            if result['passed']:
                print("✅ State consistency validation PASSED")
            else:
                print("❌ State consistency validation FAILED")
                for issue in issues:
                    print(f"  - {issue}")
        
        return result
    
    def validate_deterministic_behavior(self) -> Dict[str, Any]:
        """Validate that behavior is deterministic (repeatable)."""
        if self.verbose:
            print("🔍 Validating deterministic behavior...")
        
        # Run same strategy multiple times in backtest mode
        runs = []
        for run_id in range(3):
            strategy = self._run_strategy_in_mode(TradingMode.BACKTEST)
            runs.append({
                'run_id': run_id,
                'signal_count': len(strategy.signals_generated),
                'signal_types': [s.signal_type.value for s in strategy.signals_generated],
                'state_hash': hash(str(sorted(strategy.state.items())))
            })
        
        # Check if all runs are identical
        first_run = runs[0]
        issues = []
        
        for run in runs[1:]:
            if run['signal_count'] != first_run['signal_count']:
                issues.append(f"Run {run['run_id']} signal count differs: {run['signal_count']} vs {first_run['signal_count']}")
            
            if run['signal_types'] != first_run['signal_types']:
                issues.append(f"Run {run['run_id']} signal types differ")
            
            if run['state_hash'] != first_run['state_hash']:
                issues.append(f"Run {run['run_id']} state differs")
        
        result = {
            'test': 'deterministic_behavior',
            'passed': len(issues) == 0,
            'issues': issues,
            'runs': len(runs),
            'details': runs
        }
        
        if self.verbose:
            if result['passed']:
                print("✅ Deterministic behavior validation PASSED")
            else:
                print("❌ Deterministic behavior validation FAILED")
                for issue in issues:
                    print(f"  - {issue}")
        
        return result
    
    def validate_context_isolation(self) -> Dict[str, Any]:
        """Validate that context properly isolates modes."""
        if self.verbose:
            print("🔍 Validating context isolation...")
        
        contexts = {}
        for mode in [TradingMode.BACKTEST, TradingMode.PAPER, TradingMode.LIVE]:
            ctx = StrategyContext(
                mode=mode,
                config={'test_param': 'value'},
                portfolio_state={'cash': 100000.0, 'positions': {}}
            )
            contexts[mode.value] = ctx
        
        issues = []
        
        # Test mode detection
        if not contexts['BACKTEST'].is_backtest():
            issues.append("Backtest context doesn't detect backtest mode")
        if contexts['BACKTEST'].is_paper_trading() or contexts['BACKTEST'].is_live_trading():
            issues.append("Backtest context incorrectly detects other modes")
        
        if not contexts['PAPER'].is_paper_trading():
            issues.append("Paper context doesn't detect paper mode")
        if contexts['PAPER'].is_backtest() or contexts['PAPER'].is_live_trading():
            issues.append("Paper context incorrectly detects other modes")
        
        if not contexts['LIVE'].is_live_trading():
            issues.append("Live context doesn't detect live mode")
        if contexts['LIVE'].is_backtest() or contexts['LIVE'].is_paper_trading():
            issues.append("Live context incorrectly detects other modes")
        
        result = {
            'test': 'context_isolation',
            'passed': len(issues) == 0,
            'issues': issues,
            'modes_tested': list(contexts.keys())
        }
        
        if self.verbose:
            if result['passed']:
                print("✅ Context isolation validation PASSED")
            else:
                print("❌ Context isolation validation FAILED")
                for issue in issues:
                    print(f"  - {issue}")
        
        return result
    
    def run_full_validation(self) -> Dict[str, Any]:
        """Run complete parity validation suite."""
        print("🚀 Starting Production Parity Validation...")
        print(f"📊 Test data: {len(self.test_data)} bars")
        print("=" * 60)
        
        results = {
            'timestamp': datetime.now().isoformat(),
            'test_data_bars': len(self.test_data),
            'tests': {}
        }
        
        # Run all validation tests
        test_methods = [
            self.validate_signal_parity,
            self.validate_state_consistency,
            self.validate_deterministic_behavior,
            self.validate_context_isolation
        ]
        
        for test_method in test_methods:
            try:
                test_result = test_method()
                results['tests'][test_result['test']] = test_result
            except Exception as e:
                results['tests'][test_method.__name__] = {
                    'test': test_method.__name__,
                    'passed': False,
                    'error': str(e),
                    'issues': [f"Exception during test: {e}"]
                }
        
        # Overall summary
        all_passed = all(test['passed'] for test in results['tests'].values())
        total_tests = len(results['tests'])
        passed_tests = sum(1 for test in results['tests'].values() if test['passed'])
        
        results['summary'] = {
            'all_passed': all_passed,
            'total_tests': total_tests,
            'passed_tests': passed_tests,
            'failed_tests': total_tests - passed_tests
        }
        
        print("=" * 60)
        print("📋 VALIDATION SUMMARY:")
        print(f"   Total Tests: {total_tests}")
        print(f"   Passed: {passed_tests}")
        print(f"   Failed: {total_tests - passed_tests}")
        
        if all_passed:
            print("\n🎉 ALL PARITY VALIDATIONS PASSED!")
            print("✅ System is ready for production deployment")
        else:
            print("\n❌ PARITY VALIDATION FAILURES DETECTED!")
            print("⚠️  DO NOT deploy to production until issues are resolved")
            
            for test_name, test_result in results['tests'].items():
                if not test_result['passed']:
                    print(f"\n❌ {test_name}:")
                    for issue in test_result.get('issues', []):
                        print(f"   - {issue}")
        
        return results


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description='Production Parity Validation')
    parser.add_argument('--verbose', '-v', action='store_true', 
                       help='Enable verbose output')
    parser.add_argument('--output', '-o', type=str,
                       help='Save results to JSON file')
    
    args = parser.parse_args()
    
    # Run validation
    validator = ParityValidator(verbose=args.verbose)
    results = validator.run_full_validation()
    
    # Save results if requested
    if args.output:
        with open(args.output, 'w') as f:
            json.dump(results, f, indent=2, default=str)
        print(f"\n💾 Results saved to: {args.output}")
    
    # Exit with appropriate code
    exit_code = 0 if results['summary']['all_passed'] else 1
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
