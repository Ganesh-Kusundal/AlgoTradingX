# Checklist for Adopting the New Model Hierarchy

This checklist outlines the tasks required to adopt the new production-ready model hierarchy in the `src` and `tests` directories.

## Phase 0: Guards & Foundation (Week 1)

- [ ] **Add Architecture Tests**
  - `src`: No changes.
  - `tests`: Create `tests/architecture/test_layer_boundaries.py` to enforce dependency rules (e.g., domain must not import from infrastructure).

- [ ] **Replace Floats with `Decimal`**
  - `src`:
    - Implement `shared/value_objects/money.py` using `Decimal`.
    - Refactor all domain models in `src/domains` and `src/shared` to use `Decimal` for financial calculations instead of `float`.
  - `tests`:
    - Update unit tests for domain models to use `Decimal` and assert precision.

- [ ] **Event Envelope Infrastructure**
  - `src`: Implement `shared/events/event_envelope.py` with a standardized `EventEnvelope` for all domain and integration events.
  - `tests`: Create unit tests for `EventEnvelope` to ensure proper structure and serialization.

## Phase 1: Aggregate Roots & Invariants (Week 2-3)

- [ ] **Implement Order Aggregate**
  - `src`: Create `src/domains/trading/models/order.py` with the `Order` aggregate root and its state machine logic.
  - `tests`: Create `tests/domain/trading/test_order.py` with unit tests for the `Order` state machine, ensuring invariants are enforced.

- [ ] **Implement Portfolio Aggregate**
  - `src`: Create `src/domains/portfolio/models/portfolio.py` with the `Portfolio` aggregate root and its position management logic.
  - `tests`: Create `tests/domain/portfolio/test_portfolio.py` to test position updates, P&L calculations, and exposure limits.

- [ ] **Implement Risk Profile Aggregate**
  - `src`: Create `src/domains/risk/models/risk_profile.py` with the `RiskProfile` aggregate root and its authorization logic.
  - `tests`: Create `tests/domain/risk/test_risk_profile.py` to test the multi-layer risk authorization logic.

## Phase 2: Risk as Authoritative Gate (Week 4)

- [ ] **Implement `RiskGuardPort`**
  - `src`: Define the `RiskGuardPort` interface in `src/application/ports/outbound/risk_gateway.py`.
  - `tests`: No changes.

- [ ] **Enforce Mandatory Risk Flow**
  - `src`: Refactor the `place_order` use case in `src/application/use_cases/trading/place_order.py` to call the `RiskGuardPort` before placing an order.
  - `tests`: Create integration tests in `tests/integration/test_place_order_flow.py` to verify that orders are rejected if they fail risk authorization.

- [ ] **Configure Risk Limits**
  - `src`: Implement risk limit value objects in `src/domains/risk/models/risk_limits.py`.
  - `tests`: Create unit tests for risk limit logic.

## Phase 3: Split Fat Interfaces (Week 5)

- [ ] **Split Broker Gateway**
  - `src`:
    - Replace the existing fat broker gateway with focused ports: `OrdersPort`, `FillsPort`, and `PositionsPort` in `src/application/ports/outbound/trading_gateway.py`.
    - Update the infrastructure adapters in `src/infrastructure/adapters/brokers/` to implement these new ports.
  - `tests`:
    - Create contract tests for each new port to ensure compliance.
    - Update integration tests to use the new focused ports.

- [ ] **Separate Market Data Ports**
  - `src`: Create `BarsPort` and `TicksPort` in `src/application/ports/outbound/market_data_gateway.py`.
  - `tests`: Update tests for market data access to use the new ports.

## Phase 4: Execution Policies & Backtest Parity (Week 6-7)

- [ ] **Implement Execution Policy Value Objects**
  - `src`: Create `FillPolicy`, `SlippageModel`, and `LatencyModel` value objects in `src/domains/trading/models/`.
  - `tests`: Create unit tests for the execution policy value objects.

- [ ] **Create Policy-Driven Executors**
  - `src`: Refactor `BacktestExecutor` and `LiveExecutor` in `src/infrastructure/adapters/brokers/` to accept and use an `ExecutionPolicy`.
  - `tests`: No changes.

- [ ] **Add Golden Run Validation Test**
  - `src`: No changes.
  - `tests`: Create `tests/integration/test_execution_parity.py` to compare backtest results with a known "golden run" to ensure parity.

## Phase 5: Event Infrastructure & Outbox (Week 8)

- [ ] **Implement Outbox Pattern**
  - `src`:
    - Create an `event_outbox` table schema in `src/infrastructure/persistence/`.
    - Implement an `OutboxPublisher` in `src/infrastructure/events/` that writes events to the outbox as part of a transaction.
  - `tests`: Create integration tests to verify that events are reliably published via the outbox.

- [ ] **Implement Event Correlation**
  - `src`: Add `correlation_id` and `causation_id` to the `EventEnvelope` in `src/shared/events/event_metadata.py`.
  - `tests`: Update event-related tests to check for the presence and correctness of correlation and causation IDs.

## Phase 6: Time & Session Discipline (Week 9)

- [ ] **Implement Session Calendar**
  - `src`: Create `SessionCalendar` in `src/domains/market_data/models/session_calendar.py` to handle trading hours and holidays.
  - `tests`: Create unit tests for `SessionCalendar` to verify correct session and holiday logic.

- [ ] **Enforce Timezone-Aware Timestamps**
  - `src`:
    - Create a `Timestamp` value object in `src/shared/value_objects/timestamp.py` that enforces timezone awareness.
    - Refactor all domain models and services to use this `Timestamp` object.
  - `tests`: Update all tests that involve timestamps to use the new `Timestamp` value object.

- [ ] **Standardize Bar Timestamps**
  - `src`: Ensure all `Bar` objects in `src/domains/market_data/models/bar.py` consistently use the bar's **close** time as the timestamp.
  - `tests`: Update tests for bar data processing to reflect this convention.

## Phase 7: Performance & Streaming (Week 10)

- [ ] **Implement Backpressure Configuration**
  - `src`: Create `BackpressureConfig` in `src/domains/strategy/models/backpressure.py`.
  - `tests`: No changes.

- [ ] **Implement Streaming Tick Processing**
  - `src`: Refactor `LiveTicksAdapter` in `src/infrastructure/adapters/market_data/` to handle backpressure and dispatch ticks in batches.
  - `tests`: Create performance tests to verify that the tick processing can handle high throughput without memory issues.

- [ ] **Optimize DuckDB Queries**
  - `src`: Optimize DuckDB queries in `src/infrastructure/adapters/market_data/duckdb_bars_adapter.py` using windowed queries and partition pruning.
  - `tests`: Create performance benchmarks for DuckDB queries to measure and verify improvements.

## Final Validation (Week 11)

- [ ] **Run Comprehensive System Tests**
  - `src`: No changes.
  - `tests`: Execute all unit, integration, and end-to-end tests to ensure the entire system is working as expected.
- [ ] **Verify Architecture Compliance**
  - `src`: No changes.
  - `tests`: Run the architecture boundary tests created in Phase 0 to ensure no layer violations exist.
- [ ] **Confirm Backtest/Live Parity**
  - `src`: No changes.
  - `tests`: Run the golden run validation test to confirm that backtest and live execution produce identical results.
- [ ] **Code Review and Refinement**
  - `src` & `tests`: Conduct a final code review of all changes to ensure they adhere to the new architecture and coding standards.

