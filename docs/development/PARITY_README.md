# PARITY VERIFICATION TOOLS

## Files Created

### 📋 Comprehensive Checklist
**File**: `parity_checklist.md`
- Detailed verification guide
- Covers all aspects of parity
- Includes troubleshooting tips
- Use for thorough system validation

### ⚡ Quick Reference
**File**: `parity_quick_check.md`
- One-page daily verification
- 5-minute checks
- Essential items only
- Use for regular monitoring

### 🏃‍♂️ Automated Script
**File**: `quick_parity_check.sh`
- Executable shell script
- Runs all checks automatically
- Provides instant status
- Use daily for quick verification

## How to Use

### Daily Quick Check (Recommended)
```bash
cd /Users/apple/Downloads/AlgoTrading
./quick_parity_check.sh
```

### Detailed Verification
1. Open `parity_checklist.md`
2. Go through each section systematically
3. Check off items as you verify
4. Use troubleshooting section for any issues

### Manual Quick Check
```bash
# Copy and run these commands
python -c "from src.core.unified_strategy_interface import create_ma_crossover_strategy; create_ma_crossover_strategy(); print('✅ Strategy OK')"
python -c "from src.core.unified_data_gateway import BarBuilder; BarBuilder('M1'); print('✅ Data OK')"
python -c "from src.core.production_portfolio import Portfolio; from src.domain.value_objects import Money; Portfolio(Money(1000000,'INR'),{}); print('✅ Portfolio OK')"
python -c "from src.core.unified_engine import UnifiedEngine; UnifiedEngine({'mode':'backtest'}); print('✅ Engine OK')"
```

## What to Check For

### ✅ Good Signs
- All components load without errors
- Identical results for same inputs
- Consistent behavior across modes
- No unexpected exceptions
- Performance within acceptable ranges

### ⚠️ Warning Signs
- Different results for same data
- Mode-specific errors
- Inconsistent risk calculations
- Cost discrepancies
- Order processing differences

### ❌ Critical Issues
- Component import failures
- Strategy execution errors
- Data processing failures
- Risk management inconsistencies
- Integration breakdowns

## Quick Troubleshooting

### Strategy Issues
- Check for mode-specific code paths
- Verify strategy initialization parameters
- Test signal generation with sample data

### Data Issues
- Verify bar building logic consistency
- Check data source configurations
- Test with known good data

### Risk Issues
- Compare risk limit configurations
- Verify calculation formulas
- Test with edge cases

## Status Indicators

- ✅ **All Pass**: Production Ready
- ⚠️ **Some Issues**: Needs Investigation
- ❌ **Multiple Failures**: System Broken

---
*These tools ensure your backtest, paper, and live trading systems maintain perfect parity.*
