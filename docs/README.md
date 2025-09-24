# 📈 AlgoTrading System Documentation

**Production-Ready Algorithmic Trading Platform** built with Clean Architecture, SOLID principles, and Domain-Driven Design.

## 🏗️ **Architecture Overview**

This system implements a **hexagonal/clean architecture** with strict separation of concerns:

### **Core Layers** (Dependency Direction: Outside → Inside)

```
┌─────────────────────────────────────────┐
│  PRESENTATION LAYER                    │ ← CLI, Dashboard, API
│  └─ CLI Commands, Web Dashboard        │
├─────────────────────────────────────────┤
│  APPLICATION LAYER                     │ ← Use Cases, Services
│  └─ Trading Logic, Business Workflows  │
├─────────────────────────────────────────┤
│  DOMAIN LAYER    (Core Business)       │ ← Entities, Value Objects
│  └─ Trading Strategies, Market Data    │
├─────────────────────────────────────────┤
│  INFRASTRUCTURE LAYER                  │ ← Database, External APIs
│  └─ DuckDB, Broker APIs, File System   │
└─────────────────────────────────────────┘
```

### **Key Architectural Features**
- ✅ **SOLID Principles** - All 5 principles implemented
- ✅ **Domain-Driven Design** - Rich domain model with value objects
- ✅ **Clean Architecture** - Strict dependency inversion
- ✅ **Hexagonal Architecture** - Ports & Adapters pattern
- ✅ **Event-Driven** - Market Event → Signal Event → Order Event → Fill Event
- ✅ **Production Parity** - Identical behavior across backtest/paper/live modes

## 📁 **Source Code Structure (`src/`)**

### **🎯 Core Application Entry Points**
```
src/app/
├── trading_app.py           # Main trading application coordinator
├── live_app/main.py         # Live trading composition root
├── backtest_app/main.py     # Backtesting composition root
└── dashboard_app/main.py    # Dashboard composition root
```

### **🏛️ Domain Layer** - Business Logic (94 files)
```
src/domain/
├── entities/                # Business entities (Account, Position, Order)
├── value_objects/           # Immutable value objects
│   ├── market_data/         # Symbol, Bar, Tick, Timestamp
│   ├── portfolio/           # Money, Price, Quantity, Percentage
│   ├── trading/             # Signal, StrategyContext, SignalType
│   └── execution/           # Event, Order, Fill
├── services/                # Domain services
│   ├── trading/             # Strategy base classes & interfaces
│   └── market_data/         # Scanner services & contracts
├── strategies/              # Trading strategy implementations
├── interfaces/              # Domain ports/contracts (IStrategyExecution, etc.)
├── repositories/            # Repository interfaces
└── events/                  # Domain events
```

### **⚙️ Application Layer** - Use Cases & Business Logic
```
src/application/
├── use_cases/               # Application use cases
│   ├── market_data/         # Stream live data, load historical bars
│   ├── portfolio/           # Calculate P&L, rebalance portfolio
│   └── trading/             # Process fills, reconcile positions
├── services/                # Application services
└── ports/                   # Application ports
```

### **🔌 Infrastructure Layer** - External Concerns
```
src/infrastructure/
├── database/                # DuckDB data handlers & connections
├── configuration/           # Configuration adapters & factories
├── adapters/                # External system adapters
├── external/                # Broker APIs, market data feeds
├── persistence/             # Data persistence implementations
├── event_bus/               # Event-driven communication
├── factories/               # Object factories
├── monitoring/              # Observability & logging
└── registry/                # Component registration
```

### **💻 Presentation Layer** - User Interfaces
```
src/presentation/
├── cli/                     # Command-line interface
│   ├── cli.py              # Main CLI entry point
│   ├── commands/           # CLI command implementations
│   └── presenters/         # CLI output presenters
├── dashboard/              # Streamlit web dashboard
│   ├── dashboard.py        # Main dashboard app
│   └── components/         # Dashboard UI components
└── api/                    # REST API (future)
```

### **🔄 Adapters Layer** - External Interface Adapters
```
src/adapters/
├── broker/                  # Broker service adapters (Dhan, etc.)
├── data/                    # Data source adapters
├── external/                # Third-party service adapters
├── persistence/             # Persistence adapters
├── presentation/            # Presentation adapters
└── storage/                 # Storage adapters
```

### **📚 Shared Layer** - Cross-Cutting Concerns
```
src/shared/
├── value_objects/           # Shared value objects (Money, Quantity, etc.)
├── events/                  # Shared event definitions
└── interfaces/              # Shared interface definitions
```

## 🧪 **Testing Structure (`tests/`)**

### **Comprehensive Test Coverage** (44 test files)

```
tests/
├── unit/                    # Unit tests (isolated components)
│   ├── scanners/           # Scanner unit tests
│   └── test_*.py           # Domain unit tests
├── integration/             # Integration tests (component interaction)
│   ├── scanners/           # Scanner integration
│   └── test_*.py           # Cross-component tests
├── e2e/                     # End-to-end tests (full workflows)
│   ├── data/               # Data pipeline E2E tests
│   └── scanners/           # Scanner E2E tests
├── functional/              # Functional tests (business features)
├── performance/             # Performance benchmarks
├── architecture/            # Architecture compliance tests
├── domain/                  # Domain-specific tests
│   ├── entities/           # Entity tests
│   ├── value_objects/      # Value object tests
│   ├── services/           # Domain service tests
│   └── trading/            # Trading logic tests
├── adapters/                # Adapter tests
└── shared/                  # Shared component tests
```

### **Test Categories**
- **Unit Tests**: Isolated business logic testing
- **Integration Tests**: Component interaction validation
- **E2E Tests**: Complete workflow verification
- **Architecture Tests**: SOLID/DDD compliance checking
- **Performance Tests**: Benchmarking and profiling

## 🚀 **Quick Start for Developers**

### **Environment Setup**
```bash
# Install dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Activate virtual environment
source venv/bin/activate

# Run tests
pytest tests/

# Start development dashboard
streamlit run src/presentation/dashboard/dashboard.py
```

### **Key Entry Points**
```bash
# CLI Interface
python src/presentation/cli/cli.py --help

# Live Trading
python src/app/live_app/main.py

# Backtesting
python src/app/backtest_app/main.py

# Parity Validation (CRITICAL)
python scripts/validate_production_parity.py --verbose
```

### **Architecture Navigation**
1. **Start with Domain**: `src/domain/` - Understand business rules
2. **Check Application**: `src/application/` - See use case orchestration
3. **Review Infrastructure**: `src/infrastructure/` - External dependencies
4. **Test Everything**: `tests/` - Validate implementation

## 📋 **Documentation Organization**

### 🏗️ **Architecture**
- **`architecture/`** - System design, models, and architectural decisions
  - `DESIGN.md` - System design document
  - `MODEL_HIERARCHY.md` - Domain model hierarchy
  - `MODEL_HIERARCHY_ADOPTION_*` - Model adoption tracking
  - `IMPLEMENTATION_PLAN.md` - Implementation planning
  - `SPEC.md` - System specifications
  - `TRADING_APPLICATION_PLAN.md` - Trading app architecture
  - `src_tree_hierarchy.md` - Source code structure

### 🎯 **Achievements**
- **`achievements/`** - Project milestones and victories
  - `🎉_ENTITY_TEST_MASTERY_VICTORY.md` - Entity testing completion
  - `🎉_LAYER_VIOLATIONS_ELIMINATED.md` - Architecture cleanup success
  - `🎉_UNIT_TEST_MASTERY_COMPLETE.md` - Unit testing completion
  - `🎯_CLEAR_LOGIC_SEPARATION_ACHIEVED.md` - Logic separation success
  - `🏆_COMPLETE_UNIT_TEST_VICTORY.md` - Complete testing victory

### 🔍 **Analysis**
- **`analysis/`** - System analysis and issue identification
  - `ARCHITECTURE_VIOLATION_ANALYSIS.md` - Architecture violation analysis
  - `SCANNER_REORGANIZATION_PLAN.md` - Scanner system reorganization
  - `SCANNER_SYSTEM_ANALYSIS.md` - Scanner system analysis
  - `LOGIC_SEPARATION_ISSUES.md` - Logic separation issues
  - `LAYER_VIOLATION_CLEANUP_PLAN.md` - Layer violation cleanup

### 🚀 **Development**
- **`development/`** - Development guides and processes
  - `PARITY_VALIDATION_GUIDE.md` - Production parity validation guide
  - `parity_checklist.md` - Parity validation checklist
  - `CHANGELOG.md` - Project changelog
  - `TEST_REPORT.md` - Testing reports
  - `SYSTEM_STATUS.md` - Current system status
  - `meta/` - Project metadata and planning documents
  - `rules/` - Development rules and guidelines

### 🛠️ **Implementation**
- **`implementation/`** - Implementation reports and verification
  - `ALGOTRADING_IMPLEMENTATION_COMPLETE.md` - Implementation completion
  - `FINAL_IMPLEMENTATION_REPORT.md` - Final implementation report
  - `FINAL_IMPLEMENTATION_SUMMARY.md` - Implementation summary
  - `FINAL_IMPLEMENTATION_VERIFICATION.md` - Implementation verification
  - `WORKING_IMPLEMENTATION_VERIFICATION.md` - Working verification

### 🔗 **Integration**
- **`integration/`** - Integration guides and documentation
  - `traderv2_cache_integration.md` - TraderV2 cache integration

### 🗂️ **Meta**
- **`meta/`** - Project metadata and status tracking
  - `solid-ddd-refactoring/` - SOLID/DDD refactoring documentation
    - `status_summary_v2.md` - Current status summary
    - `diff_review.md` - Code review documentation

### 📋 **Planning**
- **`planning/`** - Project planning and strategy documents
  - `MIGRATION_PLAN.md` - System migration planning
  - `STRATEGY_CONSOLIDATION_PLAN.md` - Strategy consolidation
  - `NAMING_AND_CLEANUP_GUIDELINES.md` - Naming conventions

### 📊 **Project Reports**
- **`project_reports/`** - Comprehensive project reports
  - `COMPREHENSIVE_CLEANUP_SUMMARY.md` - Cleanup summary
  - `COMPREHENSIVE_PROGRESS_REPORT.md` - Progress report
  - `COMPREHENSIVE_REVIEW.md` - Project review
  - `IN_DEPTH_TEST_COVERAGE_REVIEW.md` - Test coverage analysis
  - `BROKER_FUNCTIONALITY_REPORT.md` - Broker functionality report
  - `CHECKLIST.md` - Project checklist

### 📖 **Runbooks**
- **`runbooks/`** - Operational runbooks
  - `backtest.md` - Backtesting operations
  - `live_trading.md` - Live trading operations

### 📈 **Status**
- **`status/`** - Current status and progress tracking
  - `PHASE_3_CONTINUATION_STATUS.md` - Phase 3 status
  - `SEPARATION_SUMMARY.md` - Component separation status

### 👥 **User Guides**
- **`user_guides/`** - End-user documentation
  - `CERTIFICATE_OF_COMPLETION.md` - Project completion certificate
  - `check_list.md` - User checklist
  - `CRUSH.md` - User guide
  - `README_CENTRALIZED_DB.md` - Database guide
  - `Successful Algorithmic Trading.pdf` - Trading guide

## 🔍 **Quick Navigation**

### For Developers
- Start with: `architecture/DESIGN.md`
- Implementation: `implementation/FINAL_IMPLEMENTATION_REPORT.md`
- Testing: `development/PARITY_VALIDATION_GUIDE.md`
- Status: `meta/solid-ddd-refactoring/status_summary_v2.md`

### For Operations
- Backtesting: `runbooks/backtest.md`
- Live Trading: `runbooks/live_trading.md`
- System Status: `development/SYSTEM_STATUS.md`

### For Project Management
- Progress: `project_reports/COMPREHENSIVE_PROGRESS_REPORT.md`
- Achievements: `achievements/` directory
- Planning: `planning/` directory

## 📝 **Document Types**

- **`.md`** - Markdown documentation
- **`.mdc`** - Markdown with custom extensions
- **`.pdf`** - PDF documents
- **`.py`** - Python documentation/examples

## 🔄 **Maintenance**

This documentation structure is maintained to:
- ✅ Provide clear organization by purpose
- ✅ Enable quick navigation to relevant information
- ✅ Support both technical and non-technical stakeholders
- ✅ Maintain historical project context
- ✅ Facilitate onboarding and knowledge transfer

---

*Last Updated: 2024-09-24*  
*Architecture: Clean Architecture with SOLID/DDD*  
*Testing: 44 test files across 7 categories*  
*Documentation: Capability-based organization*