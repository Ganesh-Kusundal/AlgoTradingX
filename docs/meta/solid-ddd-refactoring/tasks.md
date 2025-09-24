# Task Plan — SOLID DDD Refactoring

## T-01: Strategy Interface Unification (CRITICAL)
- **Goal**: Unify 26+ strategy classes under single BaseStrategy interface for production parity
- **Changes**: 
  - Consolidate 4 different strategy interfaces (`Strategy`, `BaseStrategy`, `StrategyInterface`, `StrategyProtocol`) into single protocol
  - Migrate all strategies: `MACrossoverStrategy`, `MeanReversionStrategy`, `RSIStrategy`, `SimpleMACrossoverStrategy`, `SimpleMAStrategy`
  - Ensure identical behavior across backtest/paper/live modes per `parity_checklist.md`
  - Remove duplicate strategy files and consolidate implementations
- **Tests**: Test all 26+ strategies with unified interface using real market data from 17GB database
- **Commands**: 
  ```bash
  # Verify strategy parity across modes
  python -c "from src.core.unified_strategy_interface import create_ma_crossover_strategy; strategy = create_ma_crossover_strategy(); print('✅ Strategy unification successful')"
  pytest tests/strategies/ -v --real-data-only
  ```
- **Exit Criteria**: 
  - All strategies implement single BaseStrategy protocol
  - Same strategy code runs identically in backtest/paper/live modes
  - All tests pass with real market data from `/data` directory
- **Risks**: Breaking existing strategy implementations | Mitigation: Create adapter layer during transition

## T-02: Portfolio Responsibility Separation (CRITICAL)
- **Goal**: Separate mixed concerns in portfolio classes following Single Responsibility Principle
- **Changes**:
  - Split monolithic `Portfolio` class into focused components:
    - `PositionTracker`: Only position and cash tracking
    - `RiskCalculator`: Only risk metrics calculation  
    - `PerformanceAnalyzer`: Only performance analysis
  - Remove portfolio responsibilities from `ProductionPortfolio` and `RiskAwarePortfolio`
  - Implement proper dependency injection between components
- **Tests**: Unit tests for each separated component with real portfolio data from trading.db
- **Commands**:
  ```bash
  # Test portfolio separation
  python -c "from src.core.production_portfolio import PositionTracker; tracker = PositionTracker(); print('✅ Portfolio separation successful')"
  pytest tests/core/test_portfolio_separation.py -v
  ```
- **Exit Criteria**: Each component has single, well-defined responsibility with clear interfaces
- **Risks**: Breaking existing portfolio operations | Mitigation: Maintain facade pattern during migration

## T-03: Event-Driven Architecture Fix (HIGH PRIORITY)
- **Goal**: Repair broken event loop in backtesting engine and eliminate lookahead bias
- **Changes**:
  - Fix incomplete event processing in `EventDrivenBacktester`
  - Replace `Backtest.simulate_trading()` method with proper event sequencing
  - Implement sequential processing: MarketEvent → SignalEvent → OrderEvent → FillEvent
  - Ensure events processed in chronological order with no lookahead bias
  - Add event validation and performance monitoring
- **Tests**: End-to-end event processing tests with real market data ensuring no lookahead bias
- **Commands**:
  ```bash
  # Test event sequencing
  pytest tests/core/test_event_driven_backtester.py -v --check-lookahead-bias
  python scripts/validate_event_ordering.py
  ```
- **Exit Criteria**: 
  - Event loop processes 1000+ events correctly in sequence
  - No lookahead bias in signal generation
  - Performance within 5 minutes for typical backtests
- **Risks**: Performance degradation | Mitigation: Optimize event processing and add caching

## T-04: Bounded Context Establishment (MEDIUM PRIORITY)  
- **Goal**: Create clear domain boundaries for Trading, Portfolio, Risk, and MarketData contexts
- **Changes**:
  - Reorganize scattered domain objects from `/core`, `/domain`, `/strategies`
  - Establish explicit bounded context interfaces
  - Move domain logic out of infrastructure layer
  - Create context-specific repositories and services
  - Implement anti-corruption layers between contexts
- **Tests**: Integration tests ensuring contexts communicate only through defined interfaces
- **Commands**:
  ```bash
  # Validate bounded contexts
  python scripts/analyze_context_dependencies.py
  pytest tests/domain/bounded_contexts/ -v
  ```
- **Exit Criteria**: Clear separation of concerns with no cross-context dependencies
- **Risks**: Increased complexity | Mitigation: Start with simple boundaries and evolve

## T-05: Production Risk Management Integration (HIGH PRIORITY)
- **Goal**: Implement production-ready risk management with kill switches and circuit breakers
- **Changes**:
  - Integrate existing `RiskManager` with portfolio operations
  - Implement kill switches for daily loss limits and position limits
  - Add circuit breakers for volatility thresholds
  - Create real-time risk monitoring and alerting
  - Ensure risk checks are consistent across backtest/paper/live modes
- **Tests**: Risk violation scenarios with real market data and actual position sizes
- **Commands**:
  ```bash
  # Test risk management
  python -c "from src.core.production_portfolio import RiskManager; rm = RiskManager(); print('✅ Risk management ready')"
  pytest tests/core/test_risk_management.py -v --real-positions
  ```
- **Exit Criteria**: 
  - Kill switches trigger automatically when limits breached
  - Risk calculations identical across all trading modes
  - Zero false positives in risk alerts during testing
- **Risks**: Over-conservative risk limits | Mitigation: Gradual rollout with monitoring

## T-06: Real Data Testing Framework (CRITICAL)
- **Goal**: Establish testing framework using only real market data from 17GB database
- **Changes**:
  - Remove all mock data and synthetic test data
  - Create test data factories using actual market data from `/data` directory
  - Implement data validation for all 54 test files
  - Add performance testing with large datasets (320M+ records)
  - Create test data management for 372 Indian stocks
- **Tests**: All existing tests converted to use real data
- **Commands**:
  ```bash
  # Validate real data usage
  python scripts/audit_test_data_usage.py --no-mocks-allowed
  pytest tests/ --real-data-only --coverage-report
  ```
- **Exit Criteria**: 
  - 100% of tests use real market data
  - Test suite completes in <10 minutes with real data
  - 90% code coverage maintained
- **Risks**: Slow test execution | Mitigation: Data sampling strategies and parallel testing

## T-07: Application Layer Refactoring (MEDIUM PRIORITY)
- **Goal**: Implement proper use cases and application services with dependency injection  
- **Changes**:
  - Create application services following existing composition roots in `src/app/`
  - Implement CQRS pattern for command/query separation
  - Add proper dependency injection using existing DI framework
  - Integrate with current observability system (`src/core/observability.py`)
  - Maintain compatibility with existing CLI and dashboard interfaces
- **Tests**: Integration tests for complete use case workflows
- **Commands**:
  ```bash
  # Test application layer
  pytest tests/application/ -v
  python -m src.app.backtest_app.main --test-mode
  ```
- **Exit Criteria**: All use cases execute through proper application services
- **Risks**: Breaking existing workflows | Mitigation: Maintain backward compatibility

## T-08: Infrastructure Adapter Improvements (LOW PRIORITY)
- **Goal**: Improve existing adapters and ensure consistent interfaces
- **Changes**:
  - Enhance existing broker adapters in `src/adapters/`
  - Improve storage adapters for DuckDB integration
  - Add monitoring adapters building on `src/core/observability.py`
  - Ensure all adapters implement consistent error handling
  - Maintain compatibility with Dhan API v2 and DuckDB
- **Tests**: Integration tests with real external systems
- **Commands**:
  ```bash
  # Test infrastructure adapters  
  pytest tests/adapters/ -v --integration
  python scripts/test_broker_connectivity.py
  ```
- **Exit Criteria**: All adapters work reliably with real external systems
- **Risks**: External system changes | Mitigation: Adapter pattern provides isolation

## T-09: Database Integration Optimization (LOW PRIORITY)
- **Goal**: Optimize integration with existing 17GB DuckDB database
- **Changes**:
  - Improve query performance for large datasets
  - Add connection pooling and caching strategies
  - Implement efficient data streaming for backtests
  - Optimize memory usage for 320M+ records
  - Maintain existing database schema and partitioning
- **Tests**: Performance tests with full database scale
- **Commands**:
  ```bash
  # Test database performance
  python scripts/benchmark_database_performance.py
  pytest tests/database/ -v --performance
  ```
- **Exit Criteria**: Database operations complete within performance SLOs
- **Risks**: Memory issues with large datasets | Mitigation: Streaming and pagination

## T-10: Documentation and Migration Guide (LOW PRIORITY)
- **Goal**: Create comprehensive documentation for refactored architecture
- **Changes**:
  - Update architecture documentation with new patterns
  - Create migration guide for existing strategies
  - Document all bounded contexts and interfaces
  - Add troubleshooting guide for common issues
  - Create API documentation for new interfaces
- **Tests**: Documentation accuracy validation and example code testing
- **Commands**:
  ```bash
  # Test documentation
  python scripts/validate_documentation_examples.py
  mkdocs serve --config-file docs/mkdocs.yml
  ```
- **Exit Criteria**: Complete, accurate documentation with working examples
- **Risks**: Documentation becoming outdated | Mitigation: Automated documentation testing

## Success Metrics

### Phase 1 (T-01, T-02, T-03) - Foundation
- **Strategy Unification**: All 26+ strategies use single interface ✓
- **Portfolio Separation**: Each component has single responsibility ✓
- **Event Processing**: No lookahead bias in backtesting ✓

### Phase 2 (T-04, T-05, T-06) - Production Ready
- **Bounded Contexts**: Clear domain separation ✓
- **Risk Management**: Kill switches and circuit breakers active ✓
- **Real Data Testing**: 100% real data usage in tests ✓

### Phase 3 (T-07, T-08, T-09, T-10) - Polish
- **Application Layer**: Clean use cases and services ✓
- **Infrastructure**: Reliable adapters and database integration ✓
- **Documentation**: Complete and accurate documentation ✓

## Validation Commands

### Daily Health Checks
```bash
# Strategy parity check
python scripts/verify_strategy_parity.py --all-modes

# Portfolio separation check  
python scripts/verify_portfolio_separation.py --stp-compliance

# Event processing check
python scripts/verify_event_processing.py --no-lookahead

# Risk management check
python scripts/verify_risk_management.py --production-limits

# Real data validation
python scripts/verify_real_data_usage.py --comprehensive
```

### Integration Validation
```bash
# Full system test with real data
python scripts/integration_test.py --real-data --all-strategies

# Performance validation
python scripts/performance_test.py --full-scale --benchmark

# Production readiness check
python scripts/production_readiness.py --comprehensive
```