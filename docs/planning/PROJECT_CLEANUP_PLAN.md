# Project Cleanup Plan - Checklist Compliance

## Current Violations Found

### 1. Temporal Naming Violations (Checklist #3)
- ❌ `src/scanners/support_resistance_scanner_v2.py`
- ❌ `src/scanners/volume_spike_scanner_v2.py` 
- ❌ `tests/test_v2_project_structure.py`
- ❌ `scripts/test_new_scanner_infrastructure.py`

### 2. God Classes (Checklist #13 - Classes >300 lines)
- ❌ `src/core/portfolio_separated.py` (723 lines)
- ❌ `src/adapters/data/hive_market_data_adapter.py` (708 lines)
- ❌ `src/core/unified_engine.py` (610 lines)
- ❌ `src/core/production_portfolio.py` (575 lines)
- ❌ `src/core/order_state_machine.py` (533 lines)
- ❌ `src/core/event_engine.py` (518 lines)
- ❌ `src/infrastructure/database_manager.py` (499 lines)
- ❌ `src/core/cost_slippage_modeling.py` (487 lines)

### 3. Global State Violations (Checklist #13)
- ❌ 10+ files with global variables
- ❌ Multiple singleton implementations

### 4. Duplicate Artifacts (Checklist #2)
- ❌ 10+ Manager classes with overlapping responsibilities
- ❌ Multiple database managers
- ❌ Duplicate scanner implementations

## Cleanup Actions

### Phase 1: Remove Temporal Naming (IMMEDIATE)
```bash
# Rename files to semantic names
mv src/scanners/support_resistance_scanner_v2.py src/scanners/support_resistance_scanner.py
mv src/scanners/volume_spike_scanner_v2.py src/scanners/volume_spike_scanner.py
mv tests/test_v2_project_structure.py tests/test_project_structure.py
mv scripts/test_new_scanner_infrastructure.py scripts/test_scanner_infrastructure.py
```

### Phase 2: Eliminate Duplicate Database Managers
- ✅ Keep: `src/infrastructure/database_manager.py` (unified interface)
- ❌ Remove: `src/database/` folder entirely
- ❌ Remove: `src/core/database_manager.py`
- ❌ Remove: `src/core/db_manager.py`

### Phase 3: Break Down God Classes
Split large classes following SRP:

#### `portfolio_separated.py` (723 lines) → Split into:
- `portfolio_core.py` (position management)
- `portfolio_analytics.py` (metrics/reporting)
- `portfolio_risk.py` (risk calculations)

#### `hive_market_data_adapter.py` (708 lines) → Split into:
- `hive_connection.py` (connection management)
- `hive_query_builder.py` (query construction)
- `hive_data_adapter.py` (main interface)

#### `unified_engine.py` (610 lines) → Split into:
- `trading_engine.py` (core engine)
- `engine_coordinator.py` (orchestration)
- `engine_events.py` (event handling)

### Phase 4: Remove Global State
Replace all global variables with:
- Dependency injection
- Configuration objects
- Service locator pattern (where appropriate)

### Phase 5: Implement Clean Architecture Boundaries
```
src/
├── domain/              # Business rules, entities, value objects
├── application/         # Use cases, application services  
├── infrastructure/      # Database, external services
├── adapters/           # Interface adapters
└── app/                # Composition roots
```

### Phase 6: Remove Dead Code
- Remove unused imports
- Remove commented code blocks
- Remove empty files
- Remove duplicate utilities

## Success Criteria

### Architecture (Checklist #1)
- ✅ Core is framework-free
- ✅ Ports defined in core/ports/
- ✅ Adapters in adapters/ by concern
- ✅ Composition roots wire dependencies
- ✅ Engine is deterministic

### Naming & Versioning (Checklist #3)
- ✅ No temporal names (_V2, _NEW, etc.)
- ✅ Semantic names reflect responsibility
- ✅ Version history in Git only
- ✅ No misc/ or utils2/ modules

### Code Quality (Checklist #13)
- ✅ All classes < 300 lines
- ✅ No global state or singletons
- ✅ No cyclic dependencies
- ✅ Consistent error handling
- ✅ No dead code

### Testing (Checklist #6)
- ✅ Unit tests for pure functions
- ✅ Integration tests for adapters
- ✅ Contract tests for ports
- ✅ Coverage ≥ 85%

## Implementation Order

1. **IMMEDIATE**: Fix temporal naming (5 minutes)
2. **Day 1**: Remove duplicate database managers
3. **Day 2**: Break down God classes
4. **Day 3**: Eliminate global state
5. **Day 4**: Implement clean boundaries
6. **Day 5**: Remove dead code and test

## Risk Mitigation

- Keep backup of current state
- Implement changes incrementally
- Run tests after each phase
- Maintain backward compatibility during transition
- Document breaking changes
