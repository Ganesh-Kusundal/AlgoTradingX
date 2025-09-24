# Database Layer Refactoring Plan

## Current State Analysis

### Code Smells Identified
- ❌ **Temporal Naming**: Multiple database managers with unclear responsibilities
- ❌ **Global State**: Singleton pattern abuse with mutable globals
- ❌ **God Classes**: 300+ line classes violating SRP
- ❌ **Cyclic Dependencies**: Cross-imports between layers
- ❌ **Architecture Violations**: No ports, mixed concerns
- ❌ **Primitive Obsession**: Raw strings/floats instead of value objects

### Files to Refactor/Remove
- `centralized_db.py` (385 lines) → Split into port + adapter
- `hive_db_manager.py` (261 lines) → Move to adapters/
- `db_manager.py` (132 lines) → Remove (duplicate responsibility)
- `duckdb_manager.py` (51 lines) → Remove (compatibility shim)
- `duckdb_repository.py` (449 lines) → Move to adapters/
- `duckdb_query.py` (397 lines) → Split into query builder + executor
- `data_catalog.py` (335 lines) → Move to infrastructure/
- `data_utils.py` (151 lines) → Move to shared utilities
- `data_loader.py` (57 lines) → Move to adapters/
- `live_query.py` (59 lines) → Move to adapters/
- `__init__.py` (108 lines) → Remove (violates dependency rules)

## Refactoring Phases

### Phase 1: Define Clean Architecture Boundaries

#### 1.1 Create Core Ports
```
src/core/ports/
├── market_data_port.py      # MarketDataPort interface
├── storage_port.py          # StoragePort interface  
├── query_port.py           # QueryPort interface
└── catalog_port.py         # DataCatalogPort interface
```

#### 1.2 Move Adapters to Proper Location
```
src/adapters/
├── data/
│   ├── hive_market_data_adapter.py    # From hive_db_manager.py
│   ├── duckdb_market_data_adapter.py  # From duckdb_repository.py
│   └── query_adapter.py               # From duckdb_query.py
├── storage/
│   └── duckdb_storage_adapter.py      # Storage operations
└── infrastructure/
    ├── data_catalog_adapter.py        # From data_catalog.py
    └── data_loader_adapter.py         # From data_loader.py
```

### Phase 2: Domain Value Objects

#### 2.1 Create Value Objects
```
src/domain/value_objects/
├── symbol.py              # Symbol("AAPL") with validation
├── price.py               # Price(Decimal) with currency
├── volume.py              # Volume(int) with validation  
├── date_range.py          # DateRange with business rules
├── timeframe.py           # TimeFrame enum (1m, 5m, 1h, 1d)
└── market_data_point.py   # OHLCV aggregate root
```

#### 2.2 Create Domain Entities
```
src/domain/entities/
├── market_data.py         # MarketData entity
├── symbol_metadata.py     # SymbolMetadata entity
└── data_quality.py        # DataQuality entity
```

### Phase 3: Application Services

#### 3.1 Application Services
```
src/application/services/
├── market_data_service.py     # Orchestrates market data operations
├── data_catalog_service.py    # Manages data catalog operations
└── query_service.py           # Handles complex queries
```

#### 3.2 Application Use Cases
```
src/application/use_cases/
├── get_symbol_data.py         # GetSymbolDataUseCase
├── scan_market_data.py        # ScanMarketDataUseCase
└── validate_data_quality.py   # ValidateDataQualityUseCase
```

### Phase 4: Infrastructure Layer

#### 4.1 Configuration
```
src/infrastructure/
├── config/
│   ├── database_config.py     # Database configuration
│   └── adapter_config.py      # Adapter-specific config
└── persistence/
    ├── duckdb_connection.py   # Connection management
    └── query_optimizer.py     # Query optimization
```

### Phase 5: Composition Root

#### 5.1 Dependency Injection
```
src/app/
├── composition_root.py        # Main DI container
├── database_module.py         # Database-specific bindings
└── adapter_module.py          # Adapter bindings
```

## Implementation Steps

### Step 1: Create Ports (Interfaces)
1. Define `MarketDataPort` interface
2. Define `StoragePort` interface  
3. Define `QueryPort` interface
4. Define `DataCatalogPort` interface

### Step 2: Create Value Objects
1. Implement `Symbol` value object with validation
2. Implement `Price` value object with decimal precision
3. Implement `Volume` value object with constraints
4. Implement `DateRange` value object with business rules
5. Implement `MarketDataPoint` aggregate

### Step 3: Refactor Existing Code
1. Extract `HiveMarketDataAdapter` from `hive_db_manager.py`
2. Extract `DuckDBMarketDataAdapter` from `duckdb_repository.py`
3. Split `duckdb_query.py` into builder + executor
4. Move `data_catalog.py` to infrastructure layer
5. Create application services that use ports

### Step 4: Update Composition Roots
1. Update `src/app/trading_app.py` to use DI
2. Update `src/app/backtest_app/main.py` to use DI
3. Update `src/app/live_app/main.py` to use DI

### Step 5: Remove Legacy Code
1. Delete `src/database/` folder entirely
2. Update all imports to use new structure
3. Update tests to use new architecture

## Success Criteria

### Architecture Compliance
- ✅ No cyclic dependencies (static analysis)
- ✅ Core layer has no infrastructure dependencies
- ✅ All database access goes through ports
- ✅ Composition roots handle all DI

### Code Quality
- ✅ No classes > 200 lines
- ✅ No global state or singletons
- ✅ All value objects immutable
- ✅ 100% test coverage on domain layer

### Performance
- ✅ No performance regression
- ✅ Query optimization maintained
- ✅ Connection pooling preserved

## Migration Strategy

### Backward Compatibility
1. Keep old interfaces during transition
2. Add deprecation warnings
3. Provide migration guide
4. Remove after 2 releases

### Testing Strategy
1. Create integration tests for new architecture
2. Maintain existing test coverage
3. Add contract tests for ports
4. Performance benchmarks

## Timeline
- **Week 1**: Create ports and value objects
- **Week 2**: Refactor adapters and move to proper locations  
- **Week 3**: Create application services and use cases
- **Week 4**: Update composition roots and remove legacy code
- **Week 5**: Testing and performance validation

## Risk Mitigation
- Feature flags for gradual rollout
- Comprehensive test suite
- Performance monitoring
- Rollback plan if issues arise
