# 🚨 **LAYER VIOLATION CLEANUP PLAN**

*AlgoTrading System - Clean Architecture Enforcement*

---

## ✅ **VIOLATIONS IDENTIFIED AND FIXED**

### **1. Files Moved to Correct Layer**
```bash
✅ FIXED: Moved strategy_integration.py → src/application/services/strategy/
✅ FIXED: Moved scanner_app.py → src/application/services/market_data/
```
**Reason**: These were application services misplaced in domain layer.

---

## 🗑️ **FILES TO DELETE (Obsolete with New Architecture)**

### **Scanner Files (Replaced by New Canonical Architecture)**
```bash
# DELETE: Old scanner registry (replaced by canonical registry)
rm src/domain/services/market_data/scanner_registry.py
# ✅ Replaced by: src/infrastructure/registry/scanning/scanner_registry.py

# DELETE: Old scanner base class (replaced by canonical base adapter)
rm src/domain/services/market_data/scanner_base.py  
# ✅ Replaced by: src/infrastructure/adapters/scanners/scanner_base_adapter.py

# DELETE: Old scanner implementations (replaced by canonical implementations)
rm src/domain/services/market_data/scanners.py
rm src/domain/services/market_data/volume_spike_scanner_hive.py
# ✅ Replaced by: 
#   - src/infrastructure/adapters/scanners/volume_spike_scanner.py
#   - src/infrastructure/adapters/scanners/support_resistance_scanner.py

# DELETE: Additional scanner duplicates identified earlier  
rm src/domain/services/market_data/volume_spike_scanner.py
rm src/domain/services/market_data/support_resistance_scanner.py
rm src/domain/services/market_data/modernized_volume_spike_scanner.py
rm src/domain/services/market_data/modernized_support_resistance_scanner.py
rm src/domain/services/market_data/scanner_service.py
```

---

## 🔧 **REMAINING VIOLATION TO FIX**

### **Risk Management Service**
```
❌ REMAINING: src/domain/services/risk/risk_management.py
```
**Analysis Needed**: Check if this contains legitimate domain logic or infrastructure concerns.

**Fix Options**:
1. **If Domain Logic**: Remove infrastructure imports, inject dependencies via interfaces
2. **If Application Logic**: Move to `src/application/services/risk/`
3. **If Infrastructure**: Move to `src/infrastructure/adapters/risk/`

---

## 📋 **CLEANUP EXECUTION PLAN**

### **Phase 1: Remove Obsolete Scanner Files**
```bash
cd /Users/apple/Downloads/AlgoTrading

# Remove old scanner architecture files
rm src/domain/services/market_data/scanner_registry.py
rm src/domain/services/market_data/scanner_base.py
rm src/domain/services/market_data/scanners.py
rm src/domain/services/market_data/volume_spike_scanner_hive.py

# Remove additional duplicates  
rm src/domain/services/market_data/volume_spike_scanner.py
rm src/domain/services/market_data/support_resistance_scanner.py
rm src/domain/services/market_data/modernized_volume_spike_scanner.py
rm src/domain/services/market_data/modernized_support_resistance_scanner.py
rm src/domain/services/market_data/scanner_service.py
```

### **Phase 2: Fix Risk Management**
1. **Analyze** `risk_management.py` to determine proper layer
2. **Create** proper domain interfaces if needed  
3. **Move** file to correct layer or fix dependencies

### **Phase 3: Update Import Statements**
1. **Find** all imports of deleted files
2. **Update** to use new canonical architecture
3. **Test** that all dependencies are resolved

---

## 🎯 **SUCCESS CRITERIA**

After cleanup:
- ✅ **Zero domain services importing infrastructure**  
- ✅ **No duplicate scanner implementations**
- ✅ **Single source of truth for all scanner concepts**
- ✅ **Clean layer boundaries enforced**
- ✅ **All tests passing with new architecture**

---

## 🏆 **ARCHITECTURAL BENEFITS**

1. **Clean Architecture Compliance**: Proper dependency direction enforced
2. **Single Responsibility**: Each layer has clear, focused responsibilities  
3. **Maintainability**: No circular dependencies or layer violations
4. **Testability**: Domain layer pure and easily testable
5. **Scalability**: New features follow established clean patterns

---

**Ready to execute cleanup and achieve complete architectural compliance!** 🚀

