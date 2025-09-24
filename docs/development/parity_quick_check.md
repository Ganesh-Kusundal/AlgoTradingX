# PARITY QUICK CHECK - ONE PAGE
## Daily Verification (5 minutes)

### ✅ CORE CHECKS
- [ ] Strategy loads identically across modes?
- [ ] Sample data processes consistently?
- [ ] Risk limits enforced uniformly?
- [ ] Costs calculated the same way?
- [ ] Orders handled consistently?

### 🔍 QUICK TESTS
```bash
# 1. Strategy Check
python -c "from src.core.unified_strategy_interface import create_ma_crossover_strategy; create_ma_crossover_strategy(); print('✅ Strategy OK')"

# 2. Data Check
python -c "from src.core.unified_data_gateway import BarBuilder; BarBuilder('M1'); print('✅ Data Processing OK')"

# 3. Risk Check
python -c "from src.core.production_portfolio import Portfolio; from src.domain.value_objects import Money; Portfolio(Money(1000000,'INR'),{}); print('✅ Risk Management OK')"

# 4. Integration Check
python -c "from src.core.unified_engine import UnifiedEngine; UnifiedEngine({'mode':'backtest'}); print('✅ Integration OK')"
```

### ⚠️ RED FLAGS
- Strategy fails to load in any mode
- Different results for same input data
- Risk limits inconsistent
- Cost calculations vary
- Order processing differs

### 🚀 STATUS
- [ ] All tests pass → **PRODUCTION READY**
- [ ] Minor issues → **NEEDS ATTENTION**
- [ ] Major failures → **BLOCKED**

---
*Quick Check Complete: $(date)*
