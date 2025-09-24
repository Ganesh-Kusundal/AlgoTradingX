# 🚨 **LOGIC SEPARATION ISSUES IDENTIFIED**

*Current State: Mixed Concerns Throughout Codebase*

---

## 🔥 **CRITICAL SEPARATION PROBLEMS**

### **1. Application Services with Infrastructure Concerns**

**`src/application/services/event_driven_backtester.py`**:
```python
❌ MIXED CONCERNS:
- import duckdb                           # Infrastructure concern
- sys.path.insert(0, str(project_root))  # Infrastructure concern  
- hardcoded "/Users/apple/Downloads/..."  # Infrastructure concern
- self.db_manager = get_database_manager() # Infrastructure concern
- Database validation logic                # Infrastructure concern
- Performance metrics tracking             # Infrastructure concern
```

**`src/application/services/backtest.py`**:
```python  
❌ MIXED CONCERNS:
- conn = duckdb.connect(self.db_path)     # Direct database access
- SQL query building                       # Infrastructure concern
- File path manipulation                   # Infrastructure concern
- Event queue management                   # Infrastructure concern
```

### **2. Domain Entities with Calculation Logic**

**`src/domain/entities/portfolio/portfolio.py`**:
```python
❌ MIXED CONCERNS:  
- Complex position calculation logic       # Should be Domain Service
- Price averaging calculations             # Should be Domain Service
- Position management + calculation mixed  # Should be separated
```

### **3. Duplicate Business Logic Across Layers**

**Multiple Backtesting Services**:
```
❌ DUPLICATED LOGIC:
- event_driven_backtester.py    # Event processing + infrastructure
- backtest.py                   # Similar logic + database access
- engine.py                     # Another backtesting approach
- All contain similar calculation logic
```

---

## 🎯 **PROPER SEPARATION SHOULD BE:**

### **Domain Layer (Pure Business Logic)**
```
✅ Portfolio calculations
✅ Trading rules and validation  
✅ Performance metric formulas
✅ Risk calculation algorithms
✅ Signal generation logic
```

### **Application Layer (Use Case Orchestration)**
```
✅ Backtest workflow coordination
✅ Event processing orchestration
✅ Service composition
✅ Error handling and retry logic
✅ Result aggregation
```

### **Infrastructure Layer (Technical Implementation)**
```  
✅ Database connections and queries
✅ File I/O operations
✅ External service integrations
✅ Configuration management
✅ Logging and metrics collection
```

---

## 🔧 **SPECIFIC FIXES NEEDED**

### **1. Extract Domain Services**
- **Portfolio Calculation Service**: Pure calculation logic
- **Performance Metrics Service**: Financial formula calculations
- **Risk Assessment Service**: Risk calculation algorithms

### **2. Clean Application Services**  
- **Backtest Orchestrator**: Pure workflow coordination
- **Event Processor**: Pure event handling logic  
- **Result Aggregator**: Pure result composition

### **3. Create Infrastructure Adapters**
- **Database Repository**: All database access
- **File System Service**: All file operations
- **Configuration Service**: All config management

### **4. Establish Clear Interfaces**
- **Calculation Ports**: What calculations application needs
- **Data Access Ports**: What data application needs  
- **Metrics Ports**: What metrics application needs

---

## 🚀 **SOLUTION APPROACH**

1. **Extract pure business calculations** to domain services
2. **Create clean application orchestrators** without infrastructure
3. **Build focused infrastructure adapters** for technical concerns
4. **Define clear interfaces** between layers
5. **Eliminate duplicate logic** through proper abstraction

**The goal: Each file has ONE clear responsibility and no mixed concerns!**

