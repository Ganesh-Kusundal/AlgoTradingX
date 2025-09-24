# AlgoTrading System - Production-Ready Model Hierarchy Design

## Overview

This document presents a production-ready model hierarchy for the AlgoTrading system with strict Domain-Driven Design (DDD) principles, Clean Architecture patterns, and intraday trading realities. Designed for DuckDB integration, replay/backtest/live parity, and zero-mock validation.

## Current Issues with Existing Structure

### Critical Problems Identified:
1. **Mixed Concerns**: Infrastructure and domain logic intermingled
2. **Duplicate Models**: Multiple representations of same concepts (Bar, Tick, Signal)
3. **Unclear Boundaries**: Business domains not clearly separated
4. **Dependency Violations**: Domain depending on infrastructure
5. **Inconsistent Modeling**: Same concepts modeled differently across layers
6. **Weak Aggregate Boundaries**: No explicit aggregate roots or invariants
7. **Advisory Risk Management**: Risk checks are observational, not authoritative
8. **Float Precision Issues**: Financial calculations using imprecise floating point
9. **Backtest/Live Divergence**: Execution semantics differ between simulation and production
10. **Fat Interfaces**: Overly broad ports increasing coupling

## New Model Hierarchy Design

### Core Business Domains

The system is organized around **5 Core Business Domains**:

```
┌─────────────────────────────────────────────────────────────────┐
│                    ALGOTRADING SYSTEM                           │
├─────────────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────┐ │
│  │   MARKET    │  │  TRADING    │  │ PORTFOLIO   │  │  RISK   │ │
│  │    DATA     │  │  EXECUTION  │  │ MANAGEMENT  │  │ CONTROL │ │
│  │   DOMAIN    │  │   DOMAIN    │  │   DOMAIN    │  │ DOMAIN  │ │
│  └─────────────┘  └─────────────┘  └─────────────┘  └─────────┘ │
│                           │                                     │
│                  ┌─────────────────┐                           │
│                  │    STRATEGY     │                           │
│                  │    DOMAIN       │                           │
│                  │  (Orchestrator) │                           │
│                  └─────────────────┘                           │
└─────────────────────────────────────────────────────────────────┘
```

## Production-Ready Directory Structure

```
src/
├── domains/                           # Business Domain Boundaries (DDD Bounded Contexts)
│   ├── market_data/                   # Market Data Domain
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── symbol.py              # Symbol (Aggregate Root) + lot/tick size rules
│   │   │   ├── bar.py                 # Bar (Entity) with session-aware timestamps
│   │   │   ├── tick.py                # Tick (Entity) with exchange timezone
│   │   │   ├── market_data_point.py   # MarketDataPoint (Entity)
│   │   │   └── session_calendar.py    # NSE calendar + trading sessions
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── data_aggregator.py     # OHLCV aggregation with bar-close semantics
│   │   │   ├── data_validator.py      # Tick size, lot size, timestamp validation
│   │   │   ├── session_manager.py     # Trading session + holiday logic
│   │   │   └── price_adjuster.py      # Split/dividend adjustments
│   │   ├── events/
│   │   │   ├── __init__.py
│   │   │   ├── domain_events.py       # Lightweight intra-domain events
│   │   │   └── integration_events.py  # Versioned cross-domain events (v1.*)
│   │   └── interfaces/
│   │       ├── __init__.py
│   │       ├── bars_port.py           # Windowed bars fetch + streaming
│   │       ├── ticks_port.py          # Live stream with backpressure
│   │       └── symbols_port.py        # Reference data + trading status
│   │
│   ├── trading/                       # Trading Execution Domain
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── order.py               # Order (Aggregate Root) with state machine
│   │   │   ├── fill.py                # Fill (Entity) from broker confirmations
│   │   │   ├── trade.py               # Trade (Entity) - matched fills
│   │   │   ├── execution_context.py   # ExecutionContext (Value Object)
│   │   │   ├── fill_policy.py         # FillPolicy (VO) - slippage, partial fills
│   │   │   └── latency_model.py       # LatencyModel (VO) for backtest/live parity
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── order_state_machine.py # Order state transitions + invariants
│   │   │   ├── execution_simulator.py # Backtest execution with real policies
│   │   │   ├── fill_matcher.py        # Match fills to orders (idempotent)
│   │   │   └── slippage_calculator.py # Market impact + slippage models
│   │   ├── events/
│   │   │   ├── __init__.py
│   │   │   ├── domain_events.py       # OrderPlaced, OrderFilled, etc.
│   │   │   └── integration_events.py  # v1.order.fill.reported, etc.
│   │   └── interfaces/
│   │       ├── __init__.py
│   │       ├── orders_port.py         # Place/cancel/replace orders only
│   │       ├── fills_port.py          # Subscribe to fills/executions only
│   │       └── positions_port.py      # Read-only position queries only
│   │
│   ├── portfolio/                     # Portfolio Management Domain
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── portfolio.py           # Portfolio (Aggregate Root) + exposure limits
│   │   │   ├── position.py            # Position (Entity) with FIFO/LIFO policy
│   │   │   ├── account.py             # Account (Entity) with cash + margin
│   │   │   ├── performance.py         # Performance (VO) - Sharpe, drawdown, etc.
│   │   │   ├── realization_policy.py  # RealizationPolicy (VO) - FIFO/LIFO rules
│   │   │   └── margin_calculation.py  # MarginCalculation (VO) - MTF borrowing
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── portfolio_validator.py # Enforce exposure + concentration limits
│   │   │   ├── pnl_calculator.py      # Real-time + realized P&L with interest
│   │   │   ├── performance_analyzer.py # Risk-adjusted returns, ratios
│   │   │   ├── position_reconciler.py # Reconcile broker positions vs internal
│   │   │   └── margin_manager.py      # Margin utilization + interest accrual
│   │   ├── events/
│   │   │   ├── __init__.py
│   │   │   ├── domain_events.py       # PositionOpened, PositionClosed, etc.
│   │   │   └── integration_events.py  # v1.portfolio.rebalanced, etc.
│   │   └── interfaces/
│   │       ├── __init__.py
│   │       ├── portfolio_repository.py # Portfolio state persistence
│   │       ├── account_gateway.py     # Cash/margin from broker
│   │       └── performance_store.py   # Historical performance data
│   │
│   ├── risk/                          # Risk Management Domain (Authoritative Gate)
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── risk_profile.py        # RiskProfile (Aggregate Root) + hierarchy
│   │   │   ├── risk_limit.py          # RiskLimit (VO) - per symbol/sector/global
│   │   │   ├── risk_decision.py       # RiskDecision (VO) - approved/rejected + reason
│   │   │   ├── exposure_calculation.py # ExposureCalculation (VO) - gross/net/sector
│   │   │   ├── var_calculation.py     # VaRCalculation (VO) - historical/monte carlo
│   │   │   ├── circuit_breaker.py     # CircuitBreaker (Entity) - daily loss triggers
│   │   │   └── stress_test.py         # StressTest (VO) - scenario analysis
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── risk_guard.py          # RiskGuard - authoritative order approval
│   │   │   ├── limit_enforcer.py      # Multi-layer limit checking (order→portfolio→global)
│   │   │   ├── exposure_monitor.py    # Real-time exposure tracking + alerts
│   │   │   ├── var_calculator.py      # VaR models with backtesting validation
│   │   │   └── breach_handler.py      # Automated responses to limit breaches
│   │   ├── events/
│   │   │   ├── __init__.py
│   │   │   ├── domain_events.py       # RiskLimitBreached, CircuitBreakerTriggered
│   │   │   └── integration_events.py  # v1.risk.order.rejected, etc.
│   │   └── interfaces/
│   │       ├── __init__.py
│   │       ├── risk_guard_port.py     # authorize(OrderDraft) -> RiskDecision
│   │       ├── risk_metrics_port.py   # VaR/exposure calculations (batch/stream)
│   │       └── risk_config_port.py    # Risk limit configuration + updates
│   │
│   └── strategy/                      # Strategy Domain (Thin Orchestrator)
│       ├── models/
│       │   ├── __init__.py
│       │   ├── strategy.py            # Strategy (Aggregate Root) + rotation rules
│       │   ├── trading_signal.py      # TradingSignal (VO) with rich context
│       │   ├── strategy_config.py     # StrategyConfig (VO) - params + limits
│       │   ├── signal_budget.py       # SignalBudget (VO) - max signals/cooldowns
│       │   ├── backpressure.py        # Backpressure (VO) - max symbols observed
│       │   └── cutoff_rules.py        # CutoffRules (VO) - time constraints (09:50)
│       ├── services/
│       │   ├── __init__.py
│       │   ├── strategy_orchestrator.py # Thin orchestration (consume bars → emit signals)
│       │   ├── signal_validator.py    # Signal validation + deduplication
│       │   ├── backtest_coordinator.py # Coordinate backtest with same policies as live
│       │   ├── strategy_scheduler.py  # Strategy start/stop + cutoff enforcement
│       │   └── signal_rate_limiter.py # Enforce signal budgets + cooldowns
│       ├── events/
│       │   ├── __init__.py
│       │   ├── domain_events.py       # SignalGenerated, StrategyStarted, etc.
│       │   └── integration_events.py  # v1.strategy.signal.generated, etc.
│       └── interfaces/
│           ├── __init__.py
│           ├── strategy_interface.py  # Core strategy contract (generate signals)
│           ├── signal_sink.py         # Signal output contracts (to trading)
│           └── backtest_runner.py     # Backtesting execution contracts
│
├── shared/                            # Cross-Domain Shared Models (Precision First)
│   ├── value_objects/
│   │   ├── __init__.py
│   │   ├── money.py                   # Money(Decimal, currency="INR") - NO FLOATS
│   │   ├── price.py                   # Price(Decimal, tick_size) with rounding
│   │   ├── quantity.py                # Quantity(Decimal, lot_size) with validation
│   │   ├── percentage.py              # Percentage(Decimal, 4dp) for returns/ratios
│   │   ├── timestamp.py               # Timestamp(tz-aware, Asia/Kolkata) 
│   │   ├── identifiers.py             # OrderId, SymbolId, StrategyId (UUIDs)
│   │   └── order_draft.py             # OrderDraft (VO) for risk evaluation
│   ├── enums/
│   │   ├── __init__.py
│   │   ├── trading_enums.py           # Side, OrderType, OrderState, TimeInForce
│   │   ├── market_enums.py            # SessionType, TradingStatus, ExchangeType
│   │   └── risk_enums.py              # RiskDecisionType, LimitType, BreachSeverity
│   ├── events/
│   │   ├── __init__.py
│   │   ├── event_envelope.py          # Standard envelope (id, type, occurred_at, etc.)
│   │   ├── base_events.py             # DomainEvent, IntegrationEvent base classes
│   │   ├── event_metadata.py          # Correlation, causation, schema versioning
│   │   └── system_events.py           # System-level events (startup, shutdown)
│   ├── exceptions/
│   │   ├── __init__.py
│   │   ├── domain_exceptions.py       # DomainError, AggregateNotFound, etc.
│   │   ├── validation_exceptions.py   # PrecisionError, RangeError, etc.
│   │   └── infrastructure_exceptions.py # ConnectionError, TimeoutError, etc.
│   └── policies/
│       ├── __init__.py
│       ├── precision_policy.py        # Decimal precision rules + rounding
│       ├── time_policy.py             # Timezone handling + session rules
│       └── validation_policy.py       # Cross-domain validation rules
│
├── application/                       # Application Layer (Use Cases with Risk Gates)
│   ├── use_cases/
│   │   ├── __init__.py
│   │   ├── market_data/
│   │   │   ├── __init__.py
│   │   │   ├── load_historical_bars.py # Historical data loading (DuckDB queries)
│   │   │   ├── stream_live_data.py    # Real-time data streaming with backpressure
│   │   │   └── validate_market_data.py # Data quality validation + gap detection
│   │   ├── trading/
│   │   │   ├── __init__.py
│   │   │   ├── place_order.py         # OrderDraft → RiskGuard → OrdersPort
│   │   │   ├── cancel_order.py        # Order cancellation with validation
│   │   │   ├── process_fills.py       # Idempotent fill processing
│   │   │   └── reconcile_positions.py # Position reconciliation with broker
│   │   ├── portfolio/
│   │   │   ├── __init__.py
│   │   │   ├── update_portfolio.py    # Portfolio update from fills
│   │   │   ├── calculate_pnl.py       # Real-time + realized P&L calculation
│   │   │   └── rebalance_portfolio.py # Portfolio rebalancing logic
│   │   ├── risk/
│   │   │   ├── __init__.py
│   │   │   ├── authorize_order.py     # Pre-trade risk authorization (CRITICAL)
│   │   │   ├── monitor_limits.py      # Real-time limit monitoring
│   │   │   ├── calculate_var.py       # VaR calculation + backtesting
│   │   │   └── handle_breach.py       # Automated breach response
│   │   └── strategy/
│   │       ├── __init__.py
│   │       ├── run_strategy_live.py   # Live strategy execution
│   │       ├── run_backtest.py        # Backtest with same execution policies
│   │       ├── validate_signals.py    # Signal validation + rate limiting
│   │       └── schedule_strategies.py # Strategy scheduling + cutoff enforcement
│   │
│   ├── services/                      # Application Services (Thin Coordination)
│   │   ├── __init__.py
│   │   ├── orchestration/
│   │   │   ├── __init__.py
│   │   │   ├── trading_orchestrator.py # Signal → RiskGuard → OrdersPort flow
│   │   │   ├── backtest_orchestrator.py # Coordinate backtest with live policies
│   │   │   └── portfolio_orchestrator.py # Fill → Position → Risk update flow
│   │   ├── integration/
│   │   │   ├── __init__.py
│   │   │   ├── market_data_coordinator.py # DuckDB + live stream coordination
│   │   │   ├── broker_coordinator.py  # Order/fill/position broker coordination
│   │   │   └── risk_coordinator.py    # Risk calculation + monitoring coordination
│   │   └── event_processing/
│   │       ├── __init__.py
│   │       ├── event_dispatcher.py    # Domain → Integration event mapping
│   │       ├── event_correlator.py    # Correlation + causation tracking
│   │       └── outbox_processor.py    # Reliable event publication
│   │
│   └── ports/                         # Application Ports (Split by Concern)
│       ├── __init__.py
│       ├── inbound/                   # Inbound ports (from UI/CLI/API)
│       │   ├── __init__.py
│       │   ├── trading_commands.py    # PlaceOrder, CancelOrder commands
│       │   ├── strategy_commands.py   # StartStrategy, RunBacktest commands  
│       │   ├── risk_commands.py       # UpdateLimits, AssessRisk commands
│       │   └── portfolio_queries.py   # Portfolio, positions, performance queries
│       └── outbound/                  # Outbound ports (to infrastructure)
│           ├── __init__.py
│           ├── market_data_gateway.py # BarsPort, TicksPort, SymbolsPort
│           ├── trading_gateway.py     # OrdersPort, FillsPort, PositionsPort
│           ├── risk_gateway.py        # RiskGuardPort, RiskMetricsPort
│           ├── portfolio_gateway.py   # PortfolioRepository, AccountGateway
│           └── event_gateway.py       # EventBus, EventStore, OutboxProcessor
│
├── infrastructure/                    # Infrastructure Layer (Port Implementations)
│   ├── adapters/                      # External System Adapters
│   │   ├── __init__.py
│   │   ├── market_data/
│   │   │   ├── __init__.py
│   │   │   ├── duckdb_bars_adapter.py # BarsPort impl with windowed queries
│   │   │   ├── live_ticks_adapter.py  # TicksPort impl with backpressure
│   │   │   ├── symbols_cache_adapter.py # SymbolsPort impl with NSE reference
│   │   │   └── session_calendar_adapter.py # SessionCalendar impl
│   │   ├── brokers/
│   │   │   ├── __init__.py
│   │   │   ├── orders_adapter.py      # OrdersPort impl (Dhan/simulated)
│   │   │   ├── fills_adapter.py       # FillsPort impl with idempotency
│   │   │   ├── positions_adapter.py   # PositionsPort impl with reconciliation
│   │   │   └── execution_simulator.py # BacktestExecutor with real policies
│   │   ├── risk/
│   │   │   ├── __init__.py
│   │   │   ├── risk_guard_impl.py     # RiskGuardPort implementation
│   │   │   ├── var_calculator_impl.py # VaR calculations with historical data
│   │   │   └── exposure_monitor_impl.py # Real-time exposure tracking
│   │   ├── persistence/
│   │   │   ├── __init__.py
│   │   │   ├── duckdb_repositories.py # Portfolio, Strategy, Risk repositories
│   │   │   ├── event_store_impl.py    # Event storage with DuckDB
│   │   │   └── outbox_table.py        # Outbox pattern implementation
│   │   └── external/
│   │       ├── __init__.py
│   │       ├── notification_adapter.py # Alerts/notifications
│   │       └── reference_data_adapter.py # External reference data
│   │
│   ├── configuration/                 # Configuration Management
│   │   ├── __init__.py
│   │   ├── settings.py                # Application settings with env validation
│   │   ├── database_config.py         # DuckDB connection + performance tuning
│   │   ├── broker_config.py           # Dhan API configuration + credentials
│   │   ├── risk_config.py             # Risk limits configuration
│   │   └── time_config.py             # Timezone + session configuration
│   │
│   ├── events/                        # Event Infrastructure (Reliable Pub/Sub)
│   │   ├── __init__.py
│   │   ├── event_bus.py               # In-memory event bus with retry logic
│   │   ├── outbox_publisher.py        # Transactional outbox implementation
│   │   ├── event_store_duckdb.py      # Event storage with DuckDB
│   │   ├── event_correlation.py       # Correlation + causation tracking
│   │   └── integration_handlers.py    # Cross-domain event handlers
│   │
│   ├── monitoring/                    # Observability Infrastructure
│   │   ├── __init__.py
│   │   ├── metrics_collector.py       # Performance + business metrics
│   │   ├── health_checker.py          # System health monitoring
│   │   ├── latency_tracker.py         # End-to-end latency tracking
│   │   └── alert_manager.py           # Threshold-based alerting
│   │
│   └── factories/                     # Dependency Injection
│       ├── __init__.py
│       ├── domain_factory.py          # Domain aggregate factories
│       ├── service_factory.py         # Application service wiring
│       └── adapter_factory.py         # Infrastructure adapter wiring
│
└── presentation/                      # Presentation Layer
    ├── __init__.py
    ├── cli/                           # Command Line Interface
    │   ├── __init__.py
    │   ├── commands/
    │   │   ├── __init__.py
    │   │   ├── trading_commands.py    # Trading CLI commands
    │   │   ├── strategy_commands.py   # Strategy CLI commands
    │   │   └── backtest_commands.py   # Backtesting CLI commands
    │   └── presenters/
    │       ├── __init__.py
    │       ├── trading_presenter.py   # Trading result presentation
    │       └── backtest_presenter.py  # Backtest result presentation
    │
    ├── api/                           # REST API (Future)
    │   ├── __init__.py
    │   ├── controllers/
    │   │   ├── __init__.py
    │   │   ├── trading_controller.py  # Trading API endpoints
    │   │   └── strategy_controller.py # Strategy API endpoints
    │   └── serializers/
    │       ├── __init__.py
    │       ├── trading_serializers.py # Trading data serialization
    │       └── strategy_serializers.py # Strategy data serialization
    │
    └── dashboard/                     # Web Dashboard (Future)
        ├── __init__.py
        ├── views/
        │   ├── __init__.py
        │   ├── trading_dashboard.py   # Trading dashboard views
        │   └── strategy_dashboard.py  # Strategy dashboard views
        └── components/
            ├── __init__.py
            ├── charts.py              # Chart components
            └── tables.py              # Table components
```

## Domain Model Definitions (Production-Ready Aggregates)

### Core Design Principles

#### 1. Aggregate Boundaries & Invariants
- **Explicit Aggregate Roots**: Each domain has clear aggregate roots with defined invariants
- **Consistency Boundaries**: Aggregates enforce business rules and maintain consistency
- **No Floating Point**: All financial calculations use `Decimal` for precision
- **Time Discipline**: All timestamps are timezone-aware (Asia/Kolkata) with session rules

#### 2. Event Model Architecture
```python
# Event Envelope (Standard for ALL events)
@dataclass(frozen=True)
class EventEnvelope:
    event_id: str          # UUID for deduplication
    event_type: str        # e.g., "v1.order.fill.reported"
    source: str            # Domain that generated event
    occurred_at: datetime  # Timezone-aware timestamp
    correlation_id: str    # Trace entire workflow
    causation_id: str      # Previous event that caused this
    schema_version: int    # For versioning/evolution
    payload: dict          # Event-specific data
```

#### 3. Value Objects (Immutable + Precise)
```python
# Money with NO floating point
@dataclass(frozen=True)
class Money:
    amount: Decimal
    currency: str = "INR"
    
    def add(self, other: "Money") -> "Money":
        assert self.currency == other.currency, "Currency mismatch"
        return Money(self.amount + other.amount, self.currency)

# Price with tick size enforcement
@dataclass(frozen=True)  
class Price:
    value: Decimal
    tick_size: Decimal = Decimal("0.05")  # NSE default
    
    def __post_init__(self):
        # Round to valid tick size
        remainder = self.value % self.tick_size
        if remainder != 0:
            raise ValueError(f"Invalid price {self.value} for tick size {self.tick_size}")

# Quantity with lot size validation
@dataclass(frozen=True)
class Quantity:
    value: Decimal
    lot_size: int = 1
    
    def __post_init__(self):
        if self.value % self.lot_size != 0:
            raise ValueError(f"Invalid quantity {self.value} for lot size {self.lot_size}")
```

### 1. Market Data Domain

**Aggregate Root**: `Symbol`
**Core Responsibility**: Canonical symbol definition with trading rules

```python
@dataclass
class Symbol(AggregateRoot):
    symbol_id: SymbolId
    exchange_symbol: str     # "RELIANCE-EQ"
    lot_size: int           # 1 for equity, varies for F&O
    tick_size: Decimal      # 0.05 for most stocks
    trading_status: TradingStatus
    session_calendar: SessionCalendar
    
    # INVARIANTS
    def validate_price(self, price: Price) -> bool:
        """Price must be multiple of tick_size"""
        return price.value % self.tick_size == 0
    
    def validate_quantity(self, qty: Quantity) -> bool:
        """Quantity must be multiple of lot_size"""
        return qty.value % self.lot_size == 0
        
    def is_trading_session(self, timestamp: datetime) -> bool:
        """Check if timestamp falls within trading session"""
        return self.session_calendar.is_trading_time(timestamp)
```

**Key Entities**:
```python
@dataclass  
class Bar(Entity):
    symbol_id: SymbolId
    timestamp: datetime     # Bar CLOSE time (critical for backtest)
    open_price: Price
    high_price: Price  
    low_price: Price
    close_price: Price
    volume: Quantity
    
    # INVARIANT: Monotonic timestamps within symbol
    # INVARIANT: OHLC price relationships (high >= open,close; low <= open,close)

@dataclass
class Tick(Entity):
    symbol_id: SymbolId
    timestamp: datetime     # Exchange timestamp (Asia/Kolkata)
    price: Price
    quantity: Quantity
    side: Side             # BUY/SELL from market data
    
    # INVARIANT: Timestamp must be within trading session
```

**Domain Events**:
- `BarReceived(symbol_id, bar_data)` 
- `TickReceived(symbol_id, tick_data)`
- `TradingSessionStarted(date, session_type)`

**Integration Events**:
- `v1.market_data.bar.received`
- `v1.market_data.session.started`

### 2. Trading Domain  

**Aggregate Root**: `Order`
**Core Responsibility**: Order lifecycle with state machine integrity

```python
class OrderState(Enum):
    NEW = "NEW"                    # Created but not sent
    ACKNOWLEDGED = "ACK"           # Broker confirmed receipt  
    PARTIALLY_FILLED = "PARTIAL"   # Some fills received
    FILLED = "FILLED"             # Completely filled
    CANCELLED = "CANCELLED"       # Cancelled by user/system
    REJECTED = "REJECTED"         # Rejected by broker/risk

@dataclass
class Order(AggregateRoot):
    order_id: OrderId
    symbol_id: SymbolId
    side: Side                    # BUY/SELL  
    quantity: Quantity
    price: Optional[Price]        # None for market orders
    order_type: OrderType         # MARKET/LIMIT/STOPLOSS
    state: OrderState = OrderState.NEW
    filled_quantity: Quantity = Quantity.zero()
    average_fill_price: Optional[Price] = None
    risk_approvals: Set[str] = field(default_factory=set)
    
    # INVARIANTS
    def apply_fill(self, fill: Fill) -> None:
        """Apply fill with state machine enforcement"""
        assert self.state in {OrderState.ACKNOWLEDGED, OrderState.PARTIALLY_FILLED}
        assert self.filled_quantity + fill.quantity <= self.quantity
        
        self.filled_quantity += fill.quantity
        self.state = (OrderState.FILLED if self.filled_quantity == self.quantity 
                     else OrderState.PARTIALLY_FILLED)
        
        # Recalculate average fill price
        if self.average_fill_price is None:
            self.average_fill_price = fill.price
        else:
            total_value = (self.average_fill_price.value * (self.filled_quantity - fill.quantity) + 
                          fill.price.value * fill.quantity)
            self.average_fill_price = Price(total_value / self.filled_quantity)
    
    def can_cancel(self) -> bool:
        """Orders can only be cancelled in certain states"""
        return self.state in {OrderState.NEW, OrderState.ACKNOWLEDGED, OrderState.PARTIALLY_FILLED}
    
    def requires_risk_approval(self) -> bool:
        """All orders require risk approval before submission"""
        return len(self.risk_approvals) == 0
```

**Key Entities**:
```python  
@dataclass
class Fill(Entity):
    fill_id: FillId
    order_id: OrderId
    quantity: Quantity
    price: Price
    timestamp: datetime
    execution_id: str      # Broker execution ID for deduplication
    
    # INVARIANT: Fill timestamp must be during trading session
    # INVARIANT: execution_id is unique (idempotent fill processing)

@dataclass  
class FillPolicy(ValueObject):
    """Execution policy for backtest/live parity"""
    allow_partial_fills: bool = True
    min_fill_quantity: Optional[Quantity] = None
    slippage_model: SlippageModel = field(default_factory=lambda: NoSlippage())
    latency_model: LatencyModel = field(default_factory=lambda: ZeroLatency())
    
@dataclass
class LatencyModel(ValueObject):
    """Latency simulation for backtesting"""
    order_ack_delay_ms: int = 50      # Time to acknowledgment  
    fill_delay_ms: int = 100          # Time to fill after ack
```

**Domain Events**:
- `OrderCreated(order_id, order_details)`
- `OrderAcknowledged(order_id, broker_order_id)`  
- `OrderPartiallyFilled(order_id, fill_details)`
- `OrderFilled(order_id, final_fill_details)`
- `OrderCancelled(order_id, reason)`
- `OrderRejected(order_id, rejection_reason)`

**Integration Events**:
- `v1.order.placed`
- `v1.order.fill.reported` 
- `v1.order.rejected`

### 3. Portfolio Domain

**Aggregate Root**: `Portfolio`  
**Core Responsibility**: Position management with P&L calculation integrity

```python
@dataclass
class Portfolio(AggregateRoot):
    portfolio_id: PortfolioId
    account_id: AccountId
    positions: Dict[SymbolId, Position] = field(default_factory=dict)
    cash_balance: Money = field(default_factory=lambda: Money(Decimal('100000')))
    margin_used: Money = field(default_factory=lambda: Money.zero())
    
    # INVARIANTS  
    def apply_fill(self, fill: Fill, side: Side) -> None:
        """Apply fill to position with FIFO/LIFO policy enforcement"""
        symbol_id = fill.order_id.symbol_id  # Derived from order
        
        if symbol_id not in self.positions:
            self.positions[symbol_id] = Position.empty(symbol_id)
            
        position = self.positions[symbol_id]
        
        if side == Side.BUY:
            position.increase_position(fill.quantity, fill.price)
            self.cash_balance -= Money(fill.quantity.value * fill.price.value)
        else:  # SELL
            realized_pnl = position.reduce_position(fill.quantity, fill.price)
            self.cash_balance += Money(fill.quantity.value * fill.price.value)
            
        # Remove empty positions
        if position.is_empty():
            del self.positions[symbol_id]
    
    def total_exposure(self) -> Money:
        """Calculate total portfolio exposure"""
        return sum(pos.market_value() for pos in self.positions.values())
    
    def validate_exposure_limit(self, limit: Money) -> bool:
        """Portfolio exposure cannot exceed limit"""
        return self.total_exposure() <= limit

@dataclass  
class Position(Entity):
    symbol_id: SymbolId
    quantity: Quantity
    average_price: Price
    realized_pnl: Money = field(default_factory=Money.zero)
    realization_policy: RealizationPolicy = field(default_factory=lambda: FIFOPolicy())
    
    def increase_position(self, qty: Quantity, price: Price) -> None:
        """Increase position size with weighted average price"""
        if self.quantity.value == 0:
            self.quantity = qty
            self.average_price = price
        else:
            total_cost = (self.quantity.value * self.average_price.value + 
                         qty.value * price.value)
            self.quantity += qty
            self.average_price = Price(total_cost / self.quantity.value)
    
    def reduce_position(self, qty: Quantity, price: Price) -> Money:
        """Reduce position with P&L realization"""
        assert qty <= self.quantity, "Cannot sell more than held"
        
        # Calculate realized P&L  
        pnl_per_unit = price.value - self.average_price.value
        realized_pnl = Money(qty.value * pnl_per_unit)
        
        self.quantity -= qty
        self.realized_pnl += realized_pnl
        
        return realized_pnl
    
    def market_value(self, current_price: Price) -> Money:
        """Current market value of position"""
        return Money(self.quantity.value * current_price.value)
```

**Domain Events**:
- `PositionOpened(symbol_id, initial_fill)`
- `PositionIncreased(symbol_id, fill_details)` 
- `PositionReduced(symbol_id, fill_details, realized_pnl)`
- `PositionClosed(symbol_id, final_fill, total_realized_pnl)`

**Integration Events**:
- `v1.portfolio.position.updated`
- `v1.portfolio.pnl.calculated`

### 4. Risk Domain (Authoritative Gate)

**Aggregate Root**: `RiskProfile`
**Core Responsibility**: Pre-trade authorization with multi-layer limits

```python
@dataclass
class RiskProfile(AggregateRoot):
    profile_id: RiskProfileId
    strategy_limits: Dict[StrategyId, StrategyRiskLimit] = field(default_factory=dict)
    symbol_limits: Dict[SymbolId, SymbolRiskLimit] = field(default_factory=dict)
    global_limits: GlobalRiskLimit = field(default_factory=GlobalRiskLimit)
    circuit_breakers: List[CircuitBreaker] = field(default_factory=list)
    
    def authorize_order(self, order_draft: OrderDraft, 
                       current_portfolio: Portfolio) -> RiskDecision:
        """Authoritative pre-trade risk check"""
        
        # Layer 1: Order-level checks
        order_checks = self._validate_order_level(order_draft)
        if not order_checks.is_approved:
            return RiskDecision.rejected(order_checks.reason, "ORDER_LEVEL")
            
        # Layer 2: Portfolio-level checks  
        portfolio_checks = self._validate_portfolio_level(order_draft, current_portfolio)
        if not portfolio_checks.is_approved:
            return RiskDecision.rejected(portfolio_checks.reason, "PORTFOLIO_LEVEL")
            
        # Layer 3: Global checks
        global_checks = self._validate_global_level(order_draft, current_portfolio)
        if not global_checks.is_approved:
            return RiskDecision.rejected(global_checks.reason, "GLOBAL_LEVEL")
            
        return RiskDecision.approved(f"risk_check_{uuid.uuid4()}")

@dataclass(frozen=True)
class RiskDecision(ValueObject):
    is_approved: bool
    approval_id: Optional[str]  # For tracking approved orders
    rejection_reason: Optional[str]
    rule_violated: Optional[str]
    
    @classmethod
    def approved(cls, approval_id: str) -> "RiskDecision":
        return cls(True, approval_id, None, None)
    
    @classmethod  
    def rejected(cls, reason: str, rule: str) -> "RiskDecision":
        return cls(False, None, reason, rule)

@dataclass
class GlobalRiskLimit(ValueObject):
    max_daily_loss: Money = field(default_factory=lambda: Money(Decimal('10000')))
    max_orders_per_minute: int = 10
    max_gross_exposure: Money = field(default_factory=lambda: Money(Decimal('500000')))
    max_net_exposure: Money = field(default_factory=lambda: Money(Decimal('100000')))
```

**Domain Events**:
- `RiskLimitBreached(limit_type, current_value, limit_value)`
- `CircuitBreakerTriggered(breaker_type, trigger_reason)`  
- `OrderRejected(order_id, risk_decision)`

**Integration Events**:
- `v1.risk.order.rejected`
- `v1.risk.limit.breached`
- `v1.risk.circuit_breaker.triggered`

### 5. Strategy Domain (Thin Orchestrator)

**Aggregate Root**: `Strategy`
**Core Responsibility**: Signal generation with rate limiting and scheduling

```python
@dataclass
class Strategy(AggregateRoot):
    strategy_id: StrategyId
    strategy_config: StrategyConfig
    signal_budget: SignalBudget
    cutoff_rules: CutoffRules
    backpressure_config: BackpressureConfig
    state: StrategyState = StrategyState.INACTIVE
    signals_generated_today: int = 0
    
    def can_generate_signal(self, current_time: datetime) -> bool:
        """Check if strategy can generate signal based on all constraints"""
        
        # Time cutoff check (e.g., no signals after 14:50)
        if not self.cutoff_rules.allows_signal_at(current_time):
            return False
            
        # Daily signal budget check
        if self.signals_generated_today >= self.signal_budget.max_signals_per_day:
            return False
            
        # Cooldown check  
        if self._in_cooldown_period(current_time):
            return False
            
        return True
    
    def generate_signal(self, signal_data: TradingSignalData) -> TradingSignal:
        """Generate signal with validation and rate limiting"""
        assert self.can_generate_signal(signal_data.timestamp)
        
        signal = TradingSignal(
            signal_id=SignalId.generate(),
            strategy_id=self.strategy_id,
            symbol_id=signal_data.symbol_id,
            side=signal_data.side,
            confidence=signal_data.confidence,
            timestamp=signal_data.timestamp,
            context=signal_data.context
        )
        
        self.signals_generated_today += 1
        return signal

@dataclass(frozen=True)
class TradingSignal(ValueObject):
    """Rich trading signal with complete context"""
    signal_id: SignalId
    strategy_id: StrategyId  
    symbol_id: SymbolId
    side: Side
    confidence: Percentage    # 0.0 to 1.0
    timestamp: datetime
    context: SignalContext    # Additional context for signal
    
    def to_order_draft(self, quantity: Quantity, price: Optional[Price] = None) -> OrderDraft:
        """Convert signal to order draft for risk evaluation"""
        return OrderDraft(
            symbol_id=self.symbol_id,
            side=self.side,
            quantity=quantity,
            price=price,
            order_type=OrderType.MARKET if price is None else OrderType.LIMIT,
            strategy_id=self.strategy_id,
            signal_id=self.signal_id
        )

@dataclass(frozen=True)  
class SignalBudget(ValueObject):
    max_signals_per_day: int = 50
    max_signals_per_hour: int = 10
    cooldown_minutes: int = 5     # Minimum time between signals
    
@dataclass(frozen=True)
class CutoffRules(ValueObject):
    """Time-based restrictions for signal generation"""  
    market_open_buffer_minutes: int = 15    # No signals first 15 mins
    market_close_buffer_minutes: int = 10   # No signals last 10 mins
    lunch_break_trading: bool = False       # Allow signals during lunch?
    
    def allows_signal_at(self, timestamp: datetime) -> bool:
        """Check if signals are allowed at given time"""
        # Implementation would check against NSE session times
        # with configured buffers
        pass
```

**Domain Events**:
- `SignalGenerated(signal_details)`
- `StrategyStarted(strategy_id, start_time)`
- `StrategyPaused(strategy_id, pause_reason)`
- `SignalBudgetExceeded(strategy_id, current_count, limit)`

**Integration Events**:
- `v1.strategy.signal.generated`
- `v1.strategy.started`
- `v1.strategy.budget.exceeded`

## Key Design Principles (Production-Ready Architecture)

### 1. Aggregate Boundaries (Strict DDD)
- **Explicit Aggregate Roots**: Order, Portfolio, Strategy, Symbol, RiskProfile
- **Invariant Enforcement**: Each aggregate maintains its own business rules
- **Transactional Consistency**: Changes within aggregate are atomic
- **Event-Driven Communication**: Aggregates communicate via domain events

### 2. Dependency Direction (Clean Architecture)
```
Presentation Layer (CLI/API)
       ↓ (inbound ports)
Application Layer (Use Cases + Orchestration)
       ↓ (domain interfaces)
Domain Layer (Business Logic + Events)
       ↑ (outbound ports)
Infrastructure Layer (Adapters + External Systems)
```

**Critical Rules**:
- Domain NEVER imports from Infrastructure
- Application coordinates but doesn't contain business logic
- Infrastructure implements domain interfaces

### 3. Event Architecture (Reliable + Versioned)

#### Event Types
```python
# Domain Events (intra-bounded context)
class OrderFilled(DomainEvent):
    order_id: OrderId
    fill_details: Fill
    
# Integration Events (cross-bounded context)  
class OrderFillReported(IntegrationEvent):
    event_type: str = "v1.order.fill.reported"
    schema_version: int = 1
    payload: OrderFillPayload
```

#### Event Flow
```
Domain Aggregate → Domain Event → Event Bus → Integration Event → Outbox → External Systems
```

#### Event Guarantees
- **Exactly-once publication**: Transactional outbox pattern
- **Idempotent handlers**: Events can be replayed safely
- **Correlation tracking**: Full workflow traceability
- **Schema evolution**: Versioned event contracts

### 4. Risk as Authoritative Gate (Non-Negotiable)

```python
# MANDATORY flow for ALL orders
Signal → OrderDraft → RiskGuard.authorize() → OrdersPort.place()
                           ↓
                    RiskDecision.rejected() → OrderRejected event
```

**Risk Layers**:
1. **Order Level**: Price bands, quantity limits, instrument rules
2. **Portfolio Level**: Exposure limits, concentration limits
3. **Global Level**: Daily loss limits, order rate limits

### 5. Precision & Time Discipline

#### Financial Precision
```python
# BANNED: All floating point in domain
price = 123.45  # ❌ NEVER

# REQUIRED: Decimal precision everywhere  
price = Price(Decimal("123.45"), tick_size=Decimal("0.05"))  # ✅ ALWAYS
```

#### Time Handling
```python
# BANNED: Naive datetime
timestamp = datetime.now()  # ❌ NEVER

# REQUIRED: Timezone-aware with session rules
timestamp = datetime.now(tz=ZoneInfo("Asia/Kolkata"))  # ✅ ALWAYS
is_trading = symbol.session_calendar.is_trading_time(timestamp)
```

### 6. Backtest/Live Parity (Execution Realism)

#### Execution Policies
```python
@dataclass(frozen=True)
class ExecutionPolicy:
    fill_policy: FillPolicy           # Partial fills, slippage model
    latency_model: LatencyModel       # Ack/fill delays
    market_impact: MarketImpactModel  # Price impact simulation
    
# SAME policy object used in backtest AND live
backtest_executor = BacktestExecutor(policy=execution_policy)
live_executor = LiveExecutor(policy=execution_policy)
```

#### Golden Run Validation
- Same strategy + same data + same policies = same results (within tolerance)
- Drift tolerance: ±0.01% for P&L, ±1ms for timing
- Automated regression testing for policy changes

### 7. Interface Segregation (Focused Ports)

#### Split Responsibilities
```python
# ❌ FAT interface
class BrokerGateway:
    def place_order(self, order): pass
    def get_fills(self): pass  
    def get_positions(self): pass
    def get_market_data(self): pass  # WRONG - mixed concerns

# ✅ FOCUSED interfaces
class OrdersPort:
    def place(self, order_draft: OrderDraft) -> OrderId: pass
    def cancel(self, order_id: OrderId) -> bool: pass

class FillsPort:
    def subscribe_fills(self) -> AsyncIterator[Fill]: pass
    
class PositionsPort:
    def get_positions(self) -> List[Position]: pass
```

### 8. No-Mock Testing Policy

#### Testing Levels
```python
# Unit Tests (Pure Domain)
def test_order_state_machine():
    order = Order.create(...)
    fill = Fill(...)
    order.apply_fill(fill)  # No mocks - pure business logic
    assert order.state == OrderState.PARTIALLY_FILLED

# Integration Tests (Real Systems)  
def test_duckdb_bars_adapter():
    adapter = DuckDBBarsAdapter(real_connection)
    bars = adapter.get_bars(symbol, date_range)  # Real DuckDB query
    assert len(bars) > 0

# Contract Tests (Port Compliance)
def test_orders_port_contract():
    port = DhanOrdersAdapter(real_credentials)  # Real broker
    order_id = port.place(order_draft)
    assert isinstance(order_id, OrderId)
```

#### Verification Strategy
- **Real data fixtures**: Use actual market data samples
- **Deterministic execution**: Same input → same output
- **Performance benchmarks**: Latency/throughput SLAs

## Production Benefits & Guarantees

### 1. Financial Precision Guarantees
- **Zero Float Errors**: All financial calculations use `Decimal` precision
- **Tick Size Compliance**: Prices automatically rounded to valid tick sizes
- **Lot Size Validation**: Quantities validated against instrument lot sizes
- **Currency Safety**: Money operations prevent currency mismatches

### 2. Risk Management Guarantees  
- **Pre-Trade Authorization**: ALL orders must pass risk approval
- **Multi-Layer Limits**: Order → Portfolio → Global risk checks
- **Circuit Breaker Protection**: Automated trading halts on breach
- **Real-Time Monitoring**: Continuous exposure and limit tracking

### 3. Execution Consistency Guarantees
- **Backtest/Live Parity**: Same execution policies in simulation and production
- **State Machine Integrity**: Order states follow strict business rules
- **Idempotent Processing**: Fill processing handles duplicates safely
- **Audit Trail**: Complete order lifecycle tracking with correlation IDs

### 4. Data Quality Guarantees
- **Session Validation**: All timestamps validated against trading sessions
- **Monotonic Data**: Bar timestamps enforce chronological ordering
- **Reference Data Integrity**: Symbol data includes lot/tick size rules
- **Gap Detection**: Missing data identified and flagged

### 5. Performance & Reliability Guarantees
- **Backpressure Handling**: Streaming data respects consumer capacity
- **Event Ordering**: Domain events maintain causal ordering
- **Exactly-Once Delivery**: Outbox pattern ensures reliable event publication
- **Graceful Degradation**: System continues operating during partial failures

### 6. Operational Excellence
- **Zero-Downtime Deployment**: Event-driven architecture supports rolling updates
- **Comprehensive Monitoring**: Business and technical metrics tracked
- **Automated Testing**: No-mock policy ensures real-world validation
- **Disaster Recovery**: Event sourcing enables point-in-time recovery

## Actionable Migration Plan (Measurable Exit Criteria)

### Phase 0: Guards & Foundation (Week 1)
**Objective**: Establish architectural guardrails and precision foundation

**Tasks**:
1. **Add Architecture Tests**
   ```python
   # tests/architecture/test_layer_boundaries.py
   def test_domain_never_imports_infrastructure():
       """Domain layer must never import from infrastructure"""
       violations = find_imports(from_layer="domains", to_layer="infrastructure")
       assert len(violations) == 0, f"Layer violations: {violations}"
   ```

2. **Replace Floats with Decimal**
   ```python
   # shared/value_objects/money.py
   @dataclass(frozen=True)
   class Money:
       amount: Decimal  # NO float allowed
       currency: str = "INR"
   ```

3. **Event Envelope Infrastructure**
   ```python
   # shared/events/event_envelope.py
   @dataclass(frozen=True)
   class EventEnvelope:
       event_id: str = field(default_factory=lambda: str(uuid.uuid4()))
       correlation_id: str
       occurred_at: datetime = field(default_factory=lambda: datetime.now(ZoneInfo("Asia/Kolkata")))
   ```

**Exit Criteria**:
- ✅ `pytest tests/architecture/` passes (0 layer violations)
- ✅ All domain models use `Decimal` (no `float` in domains/)
- ✅ Event envelope implemented with correlation tracking

### Phase 1: Aggregate Roots & Invariants (Week 2-3)
**Objective**: Define explicit aggregates with business rule enforcement

**Tasks**:
1. **Order Aggregate with State Machine**
   ```python
   # domains/trading/models/order.py
   class Order(AggregateRoot):
       def apply_fill(self, fill: Fill) -> None:
           assert self.state in {OrderState.ACK, OrderState.PARTIAL}
           # State machine enforcement
   ```

2. **Portfolio Aggregate with Exposure Limits**
   ```python
   # domains/portfolio/models/portfolio.py  
   class Portfolio(AggregateRoot):
       def validate_exposure_limit(self, limit: Money) -> bool:
           return self.total_exposure() <= limit
   ```

3. **Risk Profile Aggregate with Authorization**
   ```python
   # domains/risk/models/risk_profile.py
   class RiskProfile(AggregateRoot):
       def authorize_order(self, order_draft: OrderDraft) -> RiskDecision:
           # Multi-layer risk checks
   ```

**Exit Criteria**:
- ✅ All 5 aggregate roots implemented with invariants
- ✅ Unit tests for each aggregate's business rules
- ✅ State machines validated with property-based testing

### Phase 2: Risk as Authoritative Gate (Week 4)
**Objective**: Make risk management authoritative, not advisory

**Tasks**:
1. **RiskGuardPort Implementation**
   ```python
   # application/ports/outbound/risk_gateway.py
   class RiskGuardPort(ABC):
       @abstractmethod
       def authorize(self, order_draft: OrderDraft) -> RiskDecision:
           pass
   ```

2. **Mandatory Risk Flow**
   ```python
   # application/use_cases/trading/place_order.py
   class PlaceOrder:
       def __call__(self, order_draft: OrderDraft) -> OrderId:
           decision = self.risk_guard.authorize(order_draft)
           if decision.is_rejected():
               raise RiskRejectionError(decision.reason)
           return self.orders_port.place(order_draft)
   ```

3. **Risk Limit Configuration**
   ```python
   # domains/risk/models/risk_limits.py
   @dataclass
   class GlobalRiskLimit:
       max_daily_loss: Money = Money(Decimal('10000'))
       max_orders_per_minute: int = 10
   ```

**Exit Criteria**:
- ✅ ALL order placement flows through RiskGuardPort
- ✅ Risk rejection prevents order submission (integration test)
- ✅ Multi-layer limits (order/portfolio/global) implemented

### Phase 3: Split Fat Interfaces (Week 5)
**Objective**: Replace broad interfaces with focused ports

**Tasks**:
1. **Split Broker Gateway**
   ```python
   # Before (FAT)
   class BrokerGateway: 
       def place_order(self): pass
       def get_fills(self): pass
       def get_positions(self): pass
   
   # After (FOCUSED)
   class OrdersPort: 
       def place(self, order_draft: OrderDraft) -> OrderId: pass
   class FillsPort:
       def subscribe_fills(self) -> AsyncIterator[Fill]: pass
   class PositionsPort:
       def get_positions(self) -> List[Position]: pass
   ```

2. **Market Data Port Separation**
   ```python
   class BarsPort:
       def get_bars(self, symbol: Symbol, window: TimeWindow) -> List[Bar]: pass
   class TicksPort:
       def subscribe_ticks(self, symbols: List[Symbol]) -> AsyncIterator[Tick]: pass
   ```

**Exit Criteria**:
- ✅ No interface has >5 methods (focused responsibility)
- ✅ Each port serves single domain concern
- ✅ Adapter implementations updated for new ports

### Phase 4: Execution Policies & Backtest Parity (Week 6-7)
**Objective**: Ensure backtest and live execution use identical policies

**Tasks**:
1. **Execution Policy Value Objects**
   ```python
   # domains/trading/models/fill_policy.py
   @dataclass(frozen=True)
   class FillPolicy:
       allow_partial_fills: bool = True
       slippage_model: SlippageModel = NoSlippage()
       latency_model: LatencyModel = ZeroLatency()
   ```

2. **Policy-Driven Executors**
   ```python
   # infrastructure/adapters/brokers/execution_simulator.py
   class BacktestExecutor:
       def __init__(self, policy: FillPolicy): 
           self.policy = policy
   
   # infrastructure/adapters/brokers/live_executor.py  
   class LiveExecutor:
       def __init__(self, policy: FillPolicy):
           self.policy = policy  # SAME policy object
   ```

3. **Golden Run Validation**
   ```python
   # tests/integration/test_execution_parity.py
   def test_backtest_live_parity():
       policy = FillPolicy(...)
       backtest_result = run_backtest(strategy, data, policy)
       # Compare with historical live run
       assert abs(backtest_result.pnl - live_result.pnl) < tolerance
   ```

**Exit Criteria**:
- ✅ Same `FillPolicy` used in backtest and live
- ✅ Golden run test passes (±0.01% P&L tolerance)
- ✅ Execution latency models validated

### Phase 5: Event Infrastructure & Outbox (Week 8)
**Objective**: Reliable event publication with exactly-once guarantees

**Tasks**:
1. **Outbox Table Implementation**
   ```sql
   -- infrastructure/persistence/outbox_table.sql
   CREATE TABLE event_outbox (
       event_id UUID PRIMARY KEY,
       event_type VARCHAR NOT NULL,
       payload JSONB NOT NULL,
       published_at TIMESTAMP,
       correlation_id UUID NOT NULL
   );
   ```

2. **Transactional Event Publishing**
   ```python
   # infrastructure/events/outbox_publisher.py
   class OutboxPublisher:
       def publish(self, event: IntegrationEvent) -> None:
           # Store in outbox within same transaction
           # Background process publishes to external systems
   ```

3. **Event Correlation & Causation**
   ```python
   # shared/events/event_metadata.py
   @dataclass
   class EventMetadata:
       correlation_id: str  # Trace entire workflow
       causation_id: str    # Previous event that caused this
   ```

**Exit Criteria**:
- ✅ All integration events use outbox pattern
- ✅ Event replay capability implemented
- ✅ Correlation IDs trace end-to-end workflows

### Phase 6: Time & Session Discipline (Week 9)
**Objective**: Proper timezone handling and trading session validation

**Tasks**:
1. **Session Calendar Implementation**
   ```python
   # domains/market_data/models/session_calendar.py
   class SessionCalendar:
       def is_trading_time(self, timestamp: datetime) -> bool:
           # NSE trading hours: 09:15-15:30 IST
           # Handle holidays, pre-open, post-close
   ```

2. **Timezone-Aware Timestamps**
   ```python
   # shared/value_objects/timestamp.py
   @dataclass(frozen=True)
   class Timestamp:
       value: datetime  # Must be timezone-aware
       
       def __post_init__(self):
           if self.value.tzinfo is None:
               raise ValueError("Timestamp must be timezone-aware")
   ```

3. **Bar Close Time Semantics**
   ```python
   # domains/market_data/models/bar.py
   @dataclass
   class Bar:
       timestamp: datetime  # Bar CLOSE time (not open)
       # Critical for backtest accuracy
   ```

**Exit Criteria**:
- ✅ All timestamps are timezone-aware (Asia/Kolkata)
- ✅ Trading session validation implemented
- ✅ Bar timestamps represent close time consistently

### Phase 7: Performance & Streaming (Week 10)
**Objective**: Handle high-frequency data with backpressure

**Tasks**:
1. **Backpressure Configuration**
   ```python
   # domains/strategy/models/backpressure.py
   @dataclass(frozen=True)
   class BackpressureConfig:
       max_symbols_observed: int = 50
       max_signals_per_minute: int = 10
       buffer_size: int = 1000
   ```

2. **Streaming Tick Processing**
   ```python
   # infrastructure/adapters/market_data/live_ticks_adapter.py
   class LiveTicksAdapter:
       async def subscribe_ticks(self) -> AsyncIterator[Tick]:
           # Batched dispatch every 250ms
           # Respect consumer backpressure
   ```

3. **DuckDB Performance Optimization**
   ```python
   # infrastructure/adapters/market_data/duckdb_bars_adapter.py
   class DuckDBBarsAdapter:
       def get_bars(self, symbol: Symbol, window: TimeWindow) -> List[Bar]:
           # Windowed queries with coverage indexes
           # Partition pruning for performance
   ```

**Exit Criteria**:
- ✅ Tick processing handles 1000+ ticks/second
- ✅ DuckDB queries complete <100ms for daily data
- ✅ Backpressure prevents memory overflow

### Final Validation (Week 11)
**Comprehensive System Test**

**Exit Criteria (All Must Pass)**:
- ✅ 100% of orders flow: Strategy → RiskGuard → OrdersPort
- ✅ Architecture tests pass (0 layer violations)
- ✅ Golden run test passes (backtest/live parity)
- ✅ All domain numerics use Decimal (no float)
- ✅ All timestamps timezone-aware with session validation
- ✅ Event correlation traces complete workflows
- ✅ Risk rejection prevents order submission
- ✅ Performance benchmarks met (latency/throughput)

### Quick Wins (Can Start Today)

1. **Architecture Boundary Tests**
   ```bash
   pip install pytest-archunit
   # Add tests/architecture/test_boundaries.py
   ```

2. **Event Envelope + Outbox Schema**
   ```sql
   CREATE TABLE event_outbox (...);
   ```

3. **Decimal Money Implementation**
   ```python
   # Replace all float with Decimal in shared/value_objects/
   ```

4. **Basic RiskGuardPort**
   ```python
   # Simple implementation with daily loss limit
   ```

5. **Execution Policy Storage**
   ```python
   # Store FillPolicy in strategy config
   ```

This migration plan provides concrete, measurable steps to transform the current codebase into a production-ready, DDD-compliant algorithmic trading system with strong guarantees around precision, risk management, and execution consistency.
