# Design Document

## Overview

This design outlines a systematic refactoring approach to transform the existing 116-file trading system into a truly Clean Architecture compliant codebase. The current system has solid foundations but suffers from layer boundary violations, service duplication, and oversized components that need strategic restructuring.

The refactoring will be executed through 10 incremental PRs, each addressing specific architectural concerns while maintaining system functionality throughout the process.

## Architecture

### Current State Analysis

**Problematic Areas Identified:**
- **Layer Confusion**: Both `core/` (52 files, 536.7KB) and `domain/` (24 files, 167.8KB) contain business logic
- **Service Duplication**: `application/services/market_data_service.py` (459 lines) duplicates `core/services/market_data_service.py` (433 lines)
- **Oversized Components**: 5 files exceed 500 lines, violating single responsibility principle
- **Port Scattering**: Interface definitions spread across multiple locations
- **Legacy Interfaces**: Competing strategy interfaces create confusion

### Target Architecture

```
src/
├── domain/                      # PURE business rules (no dependencies)
│   ├── bounded_contexts/        # DDD contexts (execution, market_data, portfolio, risk, trading)
│   ├── entities/               # Business entities
│   ├── events/                 # Domain events
│   ├── services/               # Domain services (pure business logic)
│   └── value_objects/          # Immutable value objects
│
├── application/                 # Use cases and orchestration
│   ├── ports/                  # All interface definitions (consolidated)
│   ├── use_cases/              # Application use cases
│   └── services/               # Application services (thin coordinators)
│
├── adapters/                    # External system implementations
│   ├── broker/                 # Broker integrations
│   ├── data/                   # Data source adapters
│   ├── storage/                # Storage implementations
│   └── monitoring/             # Monitoring adapters
│
├── infrastructure/              # Cross-cutting infrastructure
│   ├── event_bus/              # Event bus implementation
│   └── database/               # Database management
│
├── apps/                        # Composition roots
│   ├── backtest/               # Backtesting application
│   ├── live/                   # Live trading application
│   └── dashboard/              # Dashboard application
│
├── strategies/                  # Strategy plugins
├── scanners/                   # Scanner plugins
├── indicators/                 # Pure calculation utilities
├── config/                     # Centralized configuration
└── shared/                     # Minimal shared utilities
```

### Dependency Rules

**Strict Dependency Direction:**
1. `domain/` → depends on nothing
2. `application/` → depends only on `domain/`
3. `adapters/` + `infrastructure/` → depend on `application/` + `domain/`
4. `apps/` → can depend on everything (composition roots)

## Components and Interfaces

### 1. Port Consolidation Strategy

**Current State:**
- Ports scattered in `core/ports/` (7 files, 675 lines)
- Some interfaces in `shared/interfaces/`
- Legacy interfaces in `interfaces/`

**Target State:**
- All ports consolidated in `application/ports/`
- Single canonical interface for each external concern
- Clear contract definitions with comprehensive documentation

**Key Ports:**
```python
# application/ports/market_data_port.py
class MarketDataPort(Protocol):
    def get_historical_data(self, symbol: Symbol, date_range: DateRange) -> List[MarketDataPoint]
    def get_real_time_data(self, symbol: Symbol) -> MarketDataPoint
    def subscribe_to_updates(self, symbols: List[Symbol], callback: Callable) -> None

# application/ports/broker_port.py  
class BrokerPort(Protocol):
    def place_order(self, order: Order) -> OrderResult
    def cancel_order(self, order_id: OrderId) -> CancelResult
    def get_positions(self) -> List[Position]

# application/ports/strategy_port.py (unified interface)
class StrategyPort(Protocol):
    def generate_signals(self, market_data: MarketDataPoint) -> List[Signal]
    def on_order_filled(self, fill_event: OrderFillEvent) -> None
    def get_strategy_state(self) -> StrategyState
```

### 2. Service Unification Design

**Market Data Services Consolidation:**

```python
# domain/services/market_data_rules.py (pure business logic)
class MarketDataRules:
    def validate_data_quality(self, data: MarketDataPoint) -> ValidationResult
    def calculate_derived_metrics(self, data: List[MarketDataPoint]) -> DerivedMetrics
    def apply_corporate_actions(self, data: MarketDataPoint, actions: List[CorporateAction]) -> MarketDataPoint

# application/services/market_data_service.py (thin coordinator)
class MarketDataService:
    def __init__(self, port: MarketDataPort, rules: MarketDataRules):
        self._port = port
        self._rules = rules
    
    def get_validated_data(self, symbol: Symbol, date_range: DateRange) -> List[MarketDataPoint]:
        raw_data = self._port.get_historical_data(symbol, date_range)
        return [self._rules.validate_data_quality(point) for point in raw_data]
```

### 3. Component Size Reduction Strategy

**Large File Decomposition Plan:**

**hive_market_data_adapter.py (709 lines) → Package:**
```
adapters/data/hive/
├── session.py          # Connection management
├── schema.py           # Schema mapping
├── queries.py          # Query building
├── reader.py           # Parquet reading
└── cache.py            # Caching logic
```

**order_state_machine.py (533 lines) → FSM Package:**
```
domain/services/order_fsm/
├── states.py           # Order states definition
├── transitions.py      # Transition table
├── guards.py           # Transition guards
└── actions.py          # State actions
```

**portfolio_separated.py (724 lines) + production_portfolio.py (575 lines) → Unified:**
```
domain/bounded_contexts/portfolio/
├── entities/
│   ├── portfolio.py    # Core portfolio entity
│   └── position.py     # Position entity
├── services/
│   ├── valuation.py    # Valuation logic
│   ├── pnl.py          # P&L calculation
│   └── allocation.py   # Allocation logic
└── policies/
    └── runtime_policies.py  # Environment-specific policies
```

### 4. Event System Architecture

**Current Issues:**
- `event_engine.py` (519 lines) mixes infrastructure with business logic
- Event bus implementation coupled with event loop

**Target Design:**
```python
# infrastructure/event_bus/event_bus.py (simple bus primitive)
class EventBus:
    def publish(self, event: DomainEvent) -> None
    def subscribe(self, event_type: Type[DomainEvent], handler: EventHandler) -> None

# application/use_cases/event_loop.py (application orchestration)
class EventLoop:
    def __init__(self, bus: EventBus, handlers: Dict[Type[DomainEvent], List[EventHandler]]):
        self._bus = bus
        self._handlers = handlers
    
    def run(self) -> None
        # Event loop logic without infrastructure concerns
```

## Data Models

### 1. Domain Model Consolidation

**Current Duplication:**
- `domain/entities/order.py` (44 lines) vs `domain/bounded_contexts/trading/entities/order.py` (141 lines)
- `domain/entities/position.py` (20 lines) vs `domain/bounded_contexts/portfolio/entities/position.py` (157 lines)

**Resolution Strategy:**
- Keep rich domain models in bounded contexts
- Remove duplicate simple entities
- Ensure single source of truth for each business concept

### 2. Value Object Optimization

**Current State:** Well-designed value objects in `domain/value_objects/`
- `market_data_point.py` (410 lines) - comprehensive but large
- `symbol.py` (253 lines) - feature-rich
- `date_range.py` (384 lines) - complex date handling

**Optimization Approach:**
- Keep existing value objects (they're well-designed)
- Extract common validation logic to shared utilities
- Add immutability enforcement where missing

### 3. Configuration Data Model

**Target Configuration Structure:**
```python
# config/settings.py
@dataclass(frozen=True)
class DatabaseConfig:
    host: str
    port: int
    database: str
    connection_pool_size: int = 10

@dataclass(frozen=True)
class TradingConfig:
    max_position_size: Decimal
    risk_limit_percentage: Decimal
    default_slippage: Decimal

@dataclass(frozen=True)
class AppConfig:
    database: DatabaseConfig
    trading: TradingConfig
    environment: Environment
    
    @classmethod
    def from_env(cls) -> 'AppConfig':
        # 12-factor app configuration loading
```

## Error Handling

### 1. Exception Hierarchy Design

**Current Issues:**
- `core/exceptions.py` (306 lines) - large exception file
- Mixed domain and infrastructure exceptions

**Target Hierarchy:**
```python
# domain/exceptions.py (domain-specific exceptions)
class DomainException(Exception): pass
class InvalidOrderException(DomainException): pass
class InsufficientFundsException(DomainException): pass
class RiskLimitExceededException(DomainException): pass

# application/exceptions.py (application-specific exceptions)
class ApplicationException(Exception): pass
class UseCaseException(ApplicationException): pass
class ValidationException(ApplicationException): pass

# adapters/exceptions.py (infrastructure exceptions)
class AdapterException(Exception): pass
class DataSourceException(AdapterException): pass
class BrokerException(AdapterException): pass
```

### 2. Result Type Pattern

**Implementation for Flow Control:**
```python
# shared/result.py
@dataclass(frozen=True)
class Result[T, E]:
    value: Optional[T] = None
    error: Optional[E] = None
    
    @property
    def is_success(self) -> bool:
        return self.error is None
    
    @property
    def is_failure(self) -> bool:
        return self.error is not None

# Usage in application services
def place_order(self, order: Order) -> Result[OrderResult, OrderError]:
    try:
        result = self._broker_port.place_order(order)
        return Result(value=result)
    except BrokerException as e:
        return Result(error=OrderError.from_broker_exception(e))
```

### 3. Error Recovery Strategies

**Graceful Degradation:**
- Market data failures → fallback to cached data
- Broker connectivity issues → queue orders for retry
- Risk system failures → conservative position sizing

## Testing Strategy

### 1. Test Architecture Alignment

**Current Strengths:**
- 65 test files (334KB, 8,959 lines)
- Good coverage across layers
- Real data integration testing

**Enhancements Needed:**
- Domain tests should be pure (no I/O)
- Application tests should use real data as specified
- Contract tests for all ports
- Property-based testing for value objects

### 2. Test Organization Post-Refactor

```
tests/
├── domain/                     # Pure unit tests
│   ├── entities/
│   ├── services/
│   └── value_objects/
├── application/                # Integration tests with real data
│   ├── use_cases/
│   └── services/
├── adapters/                   # Contract tests
│   ├── broker/
│   ├── data/
│   └── storage/
├── integration/                # Cross-layer integration
└── acceptance/                 # End-to-end scenarios
```

### 3. Testing Patterns

**Domain Testing (Pure Unit Tests):**
```python
# tests/domain/services/test_order_fsm.py
def test_order_state_transitions():
    fsm = OrderStateMachine()
    
    # Test valid transitions
    assert fsm.can_transition(OrderState.PENDING, OrderState.FILLED)
    assert not fsm.can_transition(OrderState.FILLED, OrderState.PENDING)
    
    # Test guards
    order = Order(quantity=100, price=50.0)
    assert fsm.transition(order, OrderState.PENDING, OrderState.FILLED).is_success
```

**Application Testing (Real Data):**
```python
# tests/application/services/test_market_data_service.py
def test_market_data_service_with_real_data(real_parquet_file):
    adapter = HiveMarketDataAdapter(real_parquet_file)
    service = MarketDataService(adapter, MarketDataRules())
    
    data = service.get_validated_data(Symbol("AAPL"), DateRange.last_30_days())
    assert len(data) > 0
    assert all(point.is_valid() for point in data)
```

### 4. Performance Testing

**Benchmarking Critical Paths:**
- Portfolio valuation calculation speed
- Market data ingestion throughput
- Order processing latency
- Risk calculation performance

## Implementation Phases

### Phase 1: Foundation (PRs 1-2)
- Establish dependency contracts with import-linter
- Consolidate ports in `application/ports/`
- Set up CI enforcement

### Phase 2: Service Unification (PRs 3-5)
- Resolve market data service duplication
- Extract domain rules from application services
- Begin `core/` directory elimination

### Phase 3: Component Decomposition (PRs 6-7)
- Split large adapters into focused modules
- Consolidate portfolio implementations
- Implement explicit state machines

### Phase 4: System Integration (PRs 8-10)
- Refactor event system architecture
- Unify strategy interfaces
- Complete composition root setup

## Risk Mitigation

### 1. Incremental Approach
- Each PR limited to ~400 LOC changes
- Maintain full test suite passing
- No breaking changes to external APIs

### 2. Rollback Strategy
- Each PR is independently revertible
- Feature flags for new implementations
- Parallel implementation during transitions

### 3. Performance Monitoring
- Benchmark critical paths before/after changes
- Monitor memory usage during refactoring
- Validate data processing throughput

### 4. Quality Gates
- All tests must pass before merge
- Import-linter contracts enforced
- Code coverage maintained or improved
- Performance regression detection