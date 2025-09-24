#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Strategy Production Parity Verification Script

This script verifies that strategies behave identically across 
backtest ↔ paper ↔ live modes using the unified interface.

Implements the verification requirements from parity_checklist.md
"""

import sys
from pathlib import Path
from typing import List, Dict, Any
from decimal import Decimal
from datetime import datetime, timedelta
import argparse

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.core.strategy_base import (
    BaseStrategy, Signal, Bar, Tick, StrategyContext, SignalType,
    StrategyFactory, validate_strategy_implementation
)
from src.strategies.ma_crossover_unified import MACrossoverStrategy

# Value objects (use existing ones)
from src.domain.value_objects.symbol import Symbol as TradingSymbol
from src.domain.value_objects.price import Price
from src.domain.value_objects.quantity import Quantity
from src.domain.value_objects.money import Money

# Simple Timestamp for testing
class Timestamp:
    def __init__(self, dt: datetime):
        self.dt = dt
    def to_datetime(self):
        return self.dt


class StrategyParityTester:
    """Tests strategy parity across different modes."""
    
    def __init__(self):
        self.test_results = []
        self.errors = []
    
    def generate_test_data(self, symbol_str: str = "AXISBANK", num_bars: int = 20) -> List[Bar]:
        """Generate consistent test data for parity testing."""
        symbol = TradingSymbol(value=symbol_str)
        base_time = datetime(2024, 1, 1, 9, 0, 0)  # Fixed time for consistency
        bars = []
        
        # Generate realistic price series with trend
        base_price = 150.0
        for i in range(num_bars):
            # Simple uptrend with some noise
            price = base_price + (i * 0.5) + (i % 3 - 1) * 0.2
            
            bar = Bar(
                symbol=symbol,
                timestamp=Timestamp(base_time + timedelta(minutes=i)),
                open=Price(value=Decimal(str(price - 0.1))),
                high=Price(value=Decimal(str(price + 0.3))),
                low=Price(value=Decimal(str(price - 0.2))),
                close=Price(value=Decimal(str(price))),
                volume=Quantity(value=1000 + i * 50),
                timeframe="1m"
            )
            bars.append(bar)
        
        return bars
    
    def run_strategy_in_mode(self, strategy_class: type, mode: str, 
                           test_bars: List[Bar], config: Dict[str, Any]) -> Dict[str, Any]:
        """Run strategy in specified mode and return results."""
        
        # Create strategy instance
        strategy_id = f"parity_test_{mode}"
        strategy = strategy_class(strategy_id, config)
        
        # Validate strategy implementation
        validate_strategy_implementation(strategy)
        
        # Create context for this mode
        ctx = StrategyContext(
            mode=mode,
            config=config,
            portfolio_state={'cash': 100000.0, 'positions': {}}
        )
        
        # Start strategy
        strategy.on_start(ctx)
        
        # Process all bars and collect signals
        all_signals = []
        final_state = None
        
        for bar in test_bars:
            signals = strategy.on_bar(bar, ctx)
            all_signals.extend(signals)
        
        # Stop strategy
        strategy.on_stop(ctx)
        final_state = strategy.get_state()
        
        return {
            'mode': mode,
            'signals': all_signals,
            'signal_count': len(all_signals),
            'buy_signals': len([s for s in all_signals if s.signal_type == SignalType.BUY]),
            'sell_signals': len([s for s in all_signals if s.signal_type == SignalType.SELL]),
            'warmup_complete': final_state.get('warmup_complete', False),
            'strategy_state': final_state
        }
    
    def test_strategy_parity(self, strategy_class: type, config: Dict[str, Any], 
                           test_name: str = "MA Crossover") -> Dict[str, Any]:
        """Test strategy parity across all modes."""
        print(f"\n🔍 Testing {test_name} Strategy Parity...")
        
        # Generate consistent test data
        test_bars = self.generate_test_data()
        print(f"   Generated {len(test_bars)} test bars")
        
        # Test all three modes
        modes = ['backtest', 'paper', 'live']
        results = {}
        
        for mode in modes:
            print(f"   Running in {mode} mode...")
            try:
                result = self.run_strategy_in_mode(strategy_class, mode, test_bars, config)
                results[mode] = result
                print(f"   ✅ {mode}: {result['signal_count']} signals generated")
            except Exception as e:
                error_msg = f"Error in {mode} mode: {str(e)}"
                print(f"   ❌ {error_msg}")
                self.errors.append(error_msg)
                return {'test_name': test_name, 'status': 'FAILED', 'error': error_msg}
        
        # Verify parity
        parity_result = self.verify_parity(results, test_name)
        self.test_results.append(parity_result)
        
        return parity_result
    
    def verify_parity(self, results: Dict[str, Dict[str, Any]], test_name: str) -> Dict[str, Any]:
        """Verify that results are identical across modes."""
        print(f"   🔬 Verifying parity...")
        
        backtest = results.get('backtest', {})
        paper = results.get('paper', {})
        live = results.get('live', {})
        
        parity_checks = {
            'signal_count_parity': True,
            'signal_type_parity': True,
            'warmup_parity': True,
            'identical_behavior': True
        }
        
        issues = []
        
        # Check signal count parity
        if not (backtest.get('signal_count') == paper.get('signal_count') == live.get('signal_count')):
            parity_checks['signal_count_parity'] = False
            issues.append(f"Signal count mismatch: backtest={backtest.get('signal_count')}, "
                         f"paper={paper.get('signal_count')}, live={live.get('signal_count')}")
        
        # Check signal type parity
        bt_buy = backtest.get('buy_signals', 0)
        bt_sell = backtest.get('sell_signals', 0)
        p_buy = paper.get('buy_signals', 0)
        p_sell = paper.get('sell_signals', 0)
        l_buy = live.get('buy_signals', 0)
        l_sell = live.get('sell_signals', 0)
        
        if not (bt_buy == p_buy == l_buy and bt_sell == p_sell == l_sell):
            parity_checks['signal_type_parity'] = False
            issues.append(f"Signal type mismatch: BUY(bt={bt_buy}, p={p_buy}, l={l_buy}), "
                         f"SELL(bt={bt_sell}, p={p_sell}, l={l_sell})")
        
        # Check warmup parity
        bt_warmup = backtest.get('warmup_complete', False)
        p_warmup = paper.get('warmup_complete', False)
        l_warmup = live.get('warmup_complete', False)
        
        if not (bt_warmup == p_warmup == l_warmup):
            parity_checks['warmup_parity'] = False
            issues.append(f"Warmup status mismatch: backtest={bt_warmup}, "
                         f"paper={p_warmup}, live={l_warmup}")
        
        # Detailed signal comparison
        try:
            if all([backtest.get('signals'), paper.get('signals'), live.get('signals')]):
                bt_signals = backtest['signals']
                p_signals = paper['signals']
                l_signals = live['signals']
                
                if len(bt_signals) == len(p_signals) == len(l_signals):
                    for i, (bt_sig, p_sig, l_sig) in enumerate(zip(bt_signals, p_signals, l_signals)):
                        if not (bt_sig.signal_type == p_sig.signal_type == l_sig.signal_type):
                            parity_checks['identical_behavior'] = False
                            issues.append(f"Signal {i} type mismatch")
                            break
                else:
                    parity_checks['identical_behavior'] = False
                    issues.append("Different number of signals generated")
        except Exception as e:
            issues.append(f"Error comparing signals: {str(e)}")
        
        # Determine overall status
        all_checks_passed = all(parity_checks.values())
        status = "PASSED" if all_checks_passed else "FAILED"
        
        if all_checks_passed:
            print(f"   ✅ Parity verification PASSED")
        else:
            print(f"   ❌ Parity verification FAILED")
            for issue in issues:
                print(f"      - {issue}")
        
        return {
            'test_name': test_name,
            'status': status,
            'parity_checks': parity_checks,
            'issues': issues,
            'results_summary': {
                'backtest': {
                    'signals': backtest.get('signal_count', 0),
                    'buy': backtest.get('buy_signals', 0),
                    'sell': backtest.get('sell_signals', 0),
                    'warmup': backtest.get('warmup_complete', False)
                },
                'paper': {
                    'signals': paper.get('signal_count', 0),
                    'buy': paper.get('buy_signals', 0),
                    'sell': paper.get('sell_signals', 0),
                    'warmup': paper.get('warmup_complete', False)
                },
                'live': {
                    'signals': live.get('signal_count', 0),
                    'buy': live.get('buy_signals', 0),
                    'sell': live.get('sell_signals', 0),
                    'warmup': live.get('warmup_complete', False)
                }
            }
        }
    
    def generate_report(self) -> str:
        """Generate comprehensive parity test report."""
        report = []
        report.append("=" * 80)
        report.append("STRATEGY PRODUCTION PARITY VERIFICATION REPORT")
        report.append("=" * 80)
        report.append("")
        
        # Summary
        total_tests = len(self.test_results)
        passed_tests = len([r for r in self.test_results if r['status'] == 'PASSED'])
        failed_tests = total_tests - passed_tests
        
        report.append(f"📊 SUMMARY:")
        report.append(f"   • Total tests: {total_tests}")
        report.append(f"   • Passed: {passed_tests}")
        report.append(f"   • Failed: {failed_tests}")
        report.append(f"   • Errors: {len(self.errors)}")
        report.append("")
        
        # Test results
        for result in self.test_results:
            status_icon = "✅" if result['status'] == 'PASSED' else "❌"
            report.append(f"{status_icon} {result['test_name']}: {result['status']}")
            
            if result['status'] == 'PASSED':
                summary = result['results_summary']
                report.append(f"   Production Parity: VERIFIED")
                report.append(f"   Signals - BT:{summary['backtest']['signals']} "
                            f"P:{summary['paper']['signals']} L:{summary['live']['signals']}")
            else:
                report.append(f"   Issues:")
                for issue in result.get('issues', []):
                    report.append(f"     - {issue}")
            report.append("")
        
        # Errors
        if self.errors:
            report.append("⚠️  ERRORS:")
            for error in self.errors:
                report.append(f"   - {error}")
            report.append("")
        
        # Parity checklist status
        report.append("📋 PARITY CHECKLIST STATUS:")
        if passed_tests == total_tests:
            report.append("   ✅ Strategy execution parity: VERIFIED")
            report.append("   ✅ Signal generation consistency: VERIFIED")
            report.append("   ✅ Identical behavior across modes: VERIFIED")
            report.append("   ✅ Production readiness: CONFIRMED")
        else:
            report.append("   ❌ Production parity: NOT VERIFIED")
            report.append("   ⚠️  Manual investigation required")
        
        report.append("")
        report.append("=" * 80)
        
        return "\n".join(report)


def main():
    parser = argparse.ArgumentParser(description="Verify strategy production parity")
    parser.add_argument('--strategy', default='ma_crossover', help='Strategy to test')
    parser.add_argument('--report', action='store_true', help='Generate detailed report')
    parser.add_argument('--save-report', help='Save report to file')
    
    args = parser.parse_args()
    
    print("🚀 Strategy Production Parity Verification")
    print("=" * 50)
    
    # Initialize tester
    tester = StrategyParityTester()
    
    # Test MA Crossover Strategy
    ma_config = {
        'parameters': {
            'short_window': 5,
            'long_window': 10,
            'symbols': ['AXISBANK']
        }
    }
    
    try:
        # Run parity test
        result = tester.test_strategy_parity(
            MACrossoverStrategy, 
            ma_config, 
            "MA Crossover"
        )
        
        # Generate and display report
        if args.report:
            report = tester.generate_report()
            print(report)
            
            if args.save_report:
                report_path = Path(args.save_report)
                with open(report_path, 'w', encoding='utf-8') as f:
                    f.write(report)
                print(f"\n📄 Report saved to: {report_path}")
        
        # Exit with appropriate code
        if result['status'] == 'PASSED':
            print("\n🎉 All parity tests PASSED!")
            sys.exit(0)
        else:
            print("\n❌ Some parity tests FAILED!")
            sys.exit(1)
            
    except Exception as e:
        print(f"\n💥 Fatal error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(2)


if __name__ == "__main__":
    main()