# Task Plan — Complete Algorithmic Trading Framework

This plan breaks down the implementation of the trading framework into sequential, atomic tasks, following the technical design outlined in `design.md`.

---

## Phase 1: Core Domain & Event Bus

### Task 1: Implement Core Domain Entities and Value Objects
- **Goal:** Establish the foundational data structures of the trading domain.
- **Changes:**
  - Create `src/domain/entities/order.py` (Order, OrderType, OrderStatus).
  - Create `src/domain/entities/position.py` (Position).
  - Create `src/domain/value_objects/price.py` (Price).
  - Create `src/domain/value_objects/symbol.py` (Symbol).
- **Tests:**
  - Unit tests for `Order` state transitions (e.g., `PENDING` -> `FILLED`).
  - Unit tests for `Position` updates (e.g., `update_on_fill`).
  - Unit tests for `Price` and `Symbol` value object immutability and validation.
- **Exit Criteria:** All domain entities and value objects are implemented and have passing unit tests.

### Task 2: Implement Domain Events
- **Goal:** Define the events that drive the system's logic.
- **Changes:**
  - Create `src/domain/events/market_events.py` (MarketDataEvent).
  - Create `src/domain/events/signal_events.py` (SignalEvent).
  - Create `src/domain/events/order_events.py` (OrderCreatedEvent, OrderFilledEvent).
- **Tests:**
  - Unit tests to verify the structure and payload of each event.
- **Exit Criteria:** All domain event classes are defined and tested.

### Task 3: Implement In-Memory Event Bus
- **Goal:** Create a central mechanism for components to communicate asynchronously.
- **Changes:**
  - Create `src/infrastructure/event_bus/memory.py` with `subscribe` and `publish` methods.
- **Tests:**
  - Unit test to ensure a subscribed handler is called when an event is published.
  - Unit test to handle cases with multiple subscribers for one event.
- **Exit Criteria:** A functional in-memory event bus is implemented and tested.

---

## Phase 2: Infrastructure & Data

### Task 4: Implement Repository Interfaces and Persistence
- **Goal:** Define contracts for data access and implement them using DuckDB.
- **Changes:**
  - Create `src/domain/repositories.py` with interfaces for `PositionRepository` and `TradeRepository`.
  - Create `src/infrastructure/persistence/duckdb/repositories.py` with concrete implementations.
- **Tests:**
  - Integration tests for DuckDB repositories to verify `save`, `get`, and `update` operations using a real test database.
- **Exit Criteria:** Repositories are implemented and tested against a real database.

### Task 5: Implement Data Loader Service
- **Goal:** Create a service to read Parquet data and publish market events.
- **Changes:**
  - Create `src/infrastructure/data/loaders.py` (`ParquetDataLoader`).
  - The loader will read a Parquet file for a given symbol and publish a `MarketDataEvent` for each row.
- **Tests:**
  - Integration test to verify the loader reads a real Parquet file and publishes the correct number of events to the event bus.
- **Exit Criteria:** `ParquetDataLoader` is implemented and tested.

---

## Phase 3: Strategy & Execution

### Task 6: Implement Trading Strategy
- **Goal:** Implement the trading logic based on the support/resistance and volume spike scanners.
- **Changes:**
  - Create `src/strategies/sr_volume_spike_strategy.py`.
  - The strategy will subscribe to `MarketDataEvent`.
  - It will use `SupportResistanceScanner` and `VolumeSpikeScanner` to analyze data.
  - When conditions are met, it will publish a `SignalEvent`.
- **Tests:**
  - Unit test the strategy's logic: given a `MarketDataEvent` and scanner outputs, verify it produces the correct `SignalEvent`.
- **Exit Criteria:** The trading strategy is implemented and its core logic is unit tested.

### Task 7: Implement Simulated Broker and Execution Engine
- **Goal:** Simulate order execution and portfolio management.
- **Changes:**
  - Create `src/infrastructure/brokers/simulated.py` (`SimulatedBroker`). It will subscribe to `OrderCreatedEvent` and publish `OrderFilledEvent` (simulating immediate fills at the current market price).
  - Create `src/application/services/portfolio_manager.py` (`PortfolioManager`). It will subscribe to `OrderFilledEvent` and use the `PositionRepository` to update the portfolio.
- **Tests:**
  - Integration test: publish an `OrderCreatedEvent`, verify the `SimulatedBroker` publishes an `OrderFilledEvent`, and the `PortfolioManager` correctly updates the position in the test database.
- **Exit Criteria:** The simulated execution loop is functional and tested.

---

## Phase 4: Application & Presentation

### Task 8: Implement Backtesting Service
- **Goal:** Tie all components together to run a complete backtest.
- **Changes:**
  - Create `src/application/services/backtesting.py` (`BacktestingService`).
  - This service will initialize the event bus, data loader, strategy, and execution engine.
  - It will then run the data loader and, upon completion, report performance metrics (e.g., PnL, Sharpe ratio).
- **Tests:**
  - Functional test for a full backtest run on a single symbol. Verify the final portfolio metrics are as expected.
- **Exit Criteria:** A complete backtest can be executed, and performance results are generated.

### Task 9: Implement CLI
- **Goal:** Create a command-line interface to trigger backtests.
- **Changes:**
  - Update `src/cli.py` to include a `backtest` command.
  - The command should accept arguments like `--symbol` and `--start-date`.
  - It will call the `BacktestingService` to run the backtest.
- **Tests:**
  - End-to-end test: run the CLI `backtest` command and verify it produces the expected output.
- **Exit Criteria:** The CLI can successfully launch a backtest.
