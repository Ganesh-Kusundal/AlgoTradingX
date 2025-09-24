# Implementation Plan

- [x] 1. Establish architectural contracts and tooling
  - Create import-linter configuration file to enforce dependency direction rules
  - Add ruff, mypy, and deptry configurations for code quality enforcement
  - Set up CI configuration to fail builds on architectural violations
  - Create baseline dependency graph report to track progress
  - _Requirements: 1.1, 1.2, 1.3, 1.4_

- [x] 2. Consolidate port interfaces
  - Create `application/ports/` directory structure
  - Move all interfaces from `core/ports/` to `application/ports/`
  - Update import statements across the codebase to reference new port locations
  - Remove duplicate port definitions and ensure single source of truth
  - _Requirements: 2.3, 4.2, 5.2_

- [x] 3. Unify market data services
  - Extract pure business logic from `application/services/market_data_service.py` into `domain/services/market_data_rules.py`
  - Extract pure business logic from `core/services/market_data_service.py` into domain layer
  - Refactor `application/services/market_data_service.py` to be a thin coordinator using ports and domain rules
  - Remove duplicate service implementation from core layer
  - Update all references to use the unified service
  - _Requirements: 2.1, 2.2, 2.3, 2.4_

- [ ] 4. Begin core directory elimination phase 1
  - Move `core/domain_events.py` to `domain/events/` if it contains pure domain events
  - Move `core/trading_engine.py` logic to `application/use_cases/trading_use_case.py`
  - Move `core/event_engine.py` orchestration logic to `application/use_cases/event_loop_use_case.py`
  - Keep only infrastructure concerns from event engine in `infrastructure/event_bus/`
  - Update imports and ensure all tests pass
  - _Requirements: 4.1, 4.2, 8.1, 8.4_

- [ ] 5. Implement explicit order state machine
  - Create `domain/services/order_fsm/` package structure
  - Extract state definitions from `core/order_state_machine.py` into `domain/services/order_fsm/states.py`
  - Extract transition logic into `domain/services/order_fsm/transitions.py` with configuration-driven table
  - Extract guard conditions into `domain/services/order_fsm/guards.py`
  - Extract state actions into `domain/services/order_fsm/actions.py`
  - Create comprehensive unit tests for all transitions, guards, and invalid state changes
  - _Requirements: 3.1, 3.2, 9.1, 9.2, 9.3, 9.4_

- [ ] 6. Decompose hive market data adapter
  - Create `adapters/data/hive/` package structure
  - Split `adapters/data/hive_market_data_adapter.py` into focused modules:
    - `session.py` for connection management
    - `schema.py` for schema mapping and validation
    - `queries.py` for query building and optimization
    - `reader.py` for parquet file reading
    - `cache.py` for caching logic
  - Ensure each module is under 250 lines and has single responsibility
  - Create integration tests that verify adapter functionality with real parquet files
  - _Requirements: 3.1, 3.2, 3.3, 3.4_

- [ ] 7. Consolidate portfolio implementations
  - Merge business logic from `core/portfolio_separated.py` and `core/production_portfolio.py`
  - Create unified domain entities in `domain/bounded_contexts/portfolio/entities/`
  - Extract valuation logic to `domain/bounded_contexts/portfolio/services/valuation.py`
  - Extract P&L calculation to `domain/bounded_contexts/portfolio/services/pnl.py`
  - Extract allocation logic to `domain/bounded_contexts/portfolio/services/allocation.py`
  - Move runtime-specific policies to `application/policies/portfolio_policies.py`
  - Ensure performance is maintained or improved
  - _Requirements: 2.1, 2.2, 2.3, 3.1, 3.2_

- [ ] 8. Refactor event system architecture
  - Create simple event bus primitive in `infrastructure/event_bus/event_bus.py` (under 200 lines)
  - Move event loop orchestration to `application/use_cases/event_loop.py` (under 200 lines)
  - Implement handler registration mechanism in application layer
  - Separate infrastructure concerns from business logic in event processing
  - Create explicit load order for event handlers
  - _Requirements: 3.1, 3.2, 8.1, 8.2, 8.3, 8.4_

- [ ] 9. Unify strategy interfaces
  - Remove legacy `interfaces/strategy_interface.py`
  - Create canonical `application/ports/strategy_port.py` with comprehensive interface definition
  - Refactor all strategies in `strategies/` to implement the unified StrategyPort
  - Update strategy loading and registration mechanism to use new interface
  - Ensure all existing backtests continue to work with refactored strategies
  - _Requirements: 5.1, 5.2, 5.3, 5.4_

- [ ] 10. Complete composition roots and configuration
  - Rename `app/` directory to `apps/` for clarity
  - Move application entry points to focused structure: `apps/backtest/main.py`, `apps/live/main.py`, `apps/dashboard/main.py`
  - Centralize all configuration in `config/settings.py` with 12-factor app principles
  - Create dependency injection containers in `apps/*/container.py` for proper component wiring
  - Ensure entry points are minimal and contain no business logic
  - Create smoke tests that verify each application entry point works correctly
  - _Requirements: 4.3, 4.4, 7.1, 7.2, 7.3, 7.4_

- [ ] 11. Implement comprehensive error handling
  - Create domain-specific exceptions in `domain/exceptions.py`
  - Create application-specific exceptions in `application/exceptions.py`
  - Create adapter-specific exceptions in `adapters/exceptions.py`
  - Implement Result type pattern in `shared/result.py` for flow control
  - Refactor critical paths to use Result type instead of exceptions for business flow control
  - _Requirements: 8.1, 8.2, 8.3_

- [ ] 12. Establish configuration management
  - Create typed configuration classes in `config/settings.py`
  - Implement environment variable loading with validation
  - Add configuration validation with clear error messages for invalid settings
  - Consolidate scattered configuration constants into centralized system
  - _Requirements: 7.1, 7.2, 7.3, 7.4_

- [ ] 13. Finalize core directory elimination
  - Move remaining business logic from `core/` to appropriate domain or application layers
  - Move infrastructure concerns to `infrastructure/` or `adapters/`
  - Remove `core/` directory entirely or reduce to minimal pure utility functions
  - Update all imports and ensure complete test suite passes
  - _Requirements: 4.1, 4.2, 4.5_

- [ ] 14. Enhance test architecture alignment
  - Ensure domain tests are pure unit tests with no external dependencies
  - Verify application tests use real data sources as specified
  - Create contract tests for all port implementations
  - Add property-based tests for value objects using Hypothesis
  - _Requirements: 6.1, 6.2, 6.3, 6.4_

- [ ] 15. Validate architectural compliance
  - Run import-linter to verify all dependency rules are enforced
  - Verify no files exceed 300 lines of code
  - Ensure all ports have single canonical implementations
  - Run complete test suite to verify system functionality
  - Generate final dependency graph report showing clean architecture compliance
  - _Requirements: 1.1, 1.2, 1.3, 1.4, 3.1, 3.2, 5.1, 5.2_