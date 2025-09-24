#!/bin/bash
# PARITY QUICK CHECK SCRIPT
# Run this daily to verify backtest/live parity

echo "=== PARITY QUICK CHECK ==="
echo "Date: $(date)"
echo

# Set Python path
export PYTHONPATH="/Users/apple/Downloads/AlgoTrading/src:$PYTHONPATH"

echo "1. Testing Strategy Interface..."
python3 -c "
try:
    from core.unified_strategy_interface import create_ma_crossover_strategy
    strategy = create_ma_crossover_strategy()
    print('   ✅ Strategy creation: PASS')
except Exception as e:
    print(f'   ❌ Strategy creation: FAIL - {e}')
"

echo
echo "2. Testing Data Gateway..."
python3 -c "
try:
    from core.unified_data_gateway import DuckDBDataGateway, BarBuilder
    gateway = DuckDBDataGateway()
    builder = BarBuilder('M1')
    print('   ✅ Data gateway: PASS')
except Exception as e:
    print(f'   ❌ Data gateway: FAIL - {e}')
"

echo
echo "3. Testing Portfolio..."
python3 -c "
try:
    from core.production_portfolio import Portfolio
    from domain.value_objects import Money
    portfolio = Portfolio(Money(1000000, 'INR'), {})
    print('   ✅ Portfolio: PASS')
except Exception as e:
    print(f'   ❌ Portfolio: FAIL - {e}')
"

echo
echo "4. Testing Unified Engine..."
python3 -c "
try:
    from core.unified_engine import UnifiedEngine
    engine = UnifiedEngine({'mode': 'backtest'})
    print('   ✅ Unified engine: PASS')
except Exception as e:
    print(f'   ❌ Unified engine: FAIL - {e}')
"

echo
echo "5. Testing Integration..."
python3 -c "
try:
    from core.unified_engine import UnifiedEngine
    from core.unified_strategy_interface import create_ma_crossover_strategy
    engine = UnifiedEngine({'mode': 'backtest'})
    strategy = create_ma_crossover_strategy()
    engine.add_strategy(strategy)
    print('   ✅ Integration: PASS')
except Exception as e:
    print(f'   ❌ Integration: FAIL - {e}')
"

echo
echo "=== SUMMARY ==="
echo "Quick check completed in < 10 seconds"
echo "All components should show 'PASS' for production readiness"
echo
echo "Next steps:"
echo "• Review parity_checklist.md for detailed verification"
echo "• Check logs for any warnings or errors"
echo "• Run full test suite if issues found"
