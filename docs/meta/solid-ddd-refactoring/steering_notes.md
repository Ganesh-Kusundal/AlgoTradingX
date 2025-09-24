# Steering Notes

## Critical Findings from Codebase Analysis

### Strategy Interface Problems (CRITICAL)
- **Issue**: 4 different strategy interfaces causing confusion and inconsistency
  - `Strategy` (src/core/strategy.py) - Legacy abstract class
  - `BaseStrategy` (src/core/unified_strategy_interface.py) - Production ready but not adopted
  - `StrategyInterface` (src/interfaces/strategy_interface.py) - Unused interface
  - `StrategyProtocol` (src/core/unified_strategy_interface.py) - Protocol version
- **Impact**: 26+ strategy classes with different APIs, impossible to guarantee backtest ↔ live parity
- **Action**: Unify under single `BaseStrategy` protocol with production parity guarantees

### Portfolio Responsibility Violations (CRITICAL)  
- **Issue**: Multiple portfolio classes with mixed concerns
  - `Portfolio` (src/core/portfolio.py) - Does position tracking + reporting + order management
  - `ProductionPortfolio` (src/core/production_portfolio.py) - Adds risk management to portfolio
  - `RiskAwarePortfolio` (src/core/risk_integration.py) - Adds more risk logic to portfolio
- **Impact**: Violates Single Responsibility Principle, makes testing and maintenance difficult
- **Action**: Separate into PositionTracker, RiskCalculator, PerformanceAnalyzer services

### Event Architecture Problems (HIGH PRIORITY)
- **Issue**: Broken event-driven backtesting
  - `EventDrivenBacktester` has incomplete event loop implementation
  - `Backtest.simulate_trading()` bypasses event system entirely
  - No guarantee of proper event sequencing (Market → Signal → Order → Fill)
- **Impact**: Potential lookahead bias, unrealistic backtest results
- **Action**: Fix event loop and ensure sequential processing without lookahead bias

### Domain Boundary Issues (MEDIUM PRIORITY)
- **Issue**: Mixed bounded contexts with unclear domain boundaries
  - Domain objects scattered across `/core`, `/domain`, `/strategies`
  - Business logic mixed with infrastructure concerns
  - No clear anti-corruption layers between contexts
- **Impact**: Tight coupling, difficult to test and maintain individual domains
- **Action**: Establish clear Trading, Portfolio, Risk, MarketData bounded contexts

## Coding Conventions
- **Naming**: snake_case for variables and functions, PascalCase for classes
- **Type Hints**: All functions must have complete type annotations
- **Documentation**: Docstrings for all public methods and classes
- **Imports**: Absolute imports with proper organization (standard library, third-party, local)

## Tech Choices

### Leverage Existing Infrastructure (DO NOT CHANGE)
- **Database**: Continue using 17GB DuckDB database (372 symbols, 320M+ records)
- **Broker**: Maintain Dhan API v2 integration  
- **Observability**: Build on existing `src/core/observability.py` system
- **Dependency Injection**: Use existing composition roots in `src/app/*/main.py`
- **Testing**: pytest with REAL data from `/data` directory (NO mocks allowed per spec.mdc)

### Architecture Patterns (IMPLEMENT)
- **Strategy Interface**: Single `BaseStrategy` protocol for all strategies
- **Domain Events**: Event sourcing with proper sequencing
- **CQRS**: Command/Query separation building on existing patterns  
- **Bounded Contexts**: Clear domain boundaries with anti-corruption layers
- **Risk Management**: Production-ready with kill switches and circuit breakers

## Do / Don't

### Critical Rules Based on Analysis
- **DO**: Fix strategy interface chaos - unify all 26+ strategies under single `BaseStrategy`
- **DO**: Separate portfolio concerns - position tracking ≠ risk calculation ≠ performance analysis
- **DO**: Fix event-driven backtesting - no more bypassing event system with `simulate_trading()`
- **DO**: Use ONLY real market data from 17GB database - zero tolerance for mocks per spec.mdc
- **DO**: Implement production parity - identical behavior across backtest/paper/live modes
- **DO**: Add kill switches and circuit breakers - production risk management is non-negotiable

### Architecture Rules
- **DO**: Use composition over inheritance (current system has too much inheritance)
- **DO**: Implement bounded contexts properly - Trading, Portfolio, Risk, MarketData
- **DO**: Follow Single Responsibility Principle - each class has ONE job
- **DO**: Use dependency injection - leverage existing DI in `src/app/`
- **DO**: Build on existing observability system in `src/core/observability.py`

### Forbidden Patterns
- **DON'T**: Create more strategy interfaces - we already have 4, need to consolidate to 1
- **DON'T**: Add more portfolio classes - fix the 3 existing ones instead
- **DON'T**: Use mocks or synthetic data - real market data only per spec.mdc
- **DON'T**: Break existing database schema - 17GB DuckDB works, don't change it
- **DON'T**: Modify external API contracts - CLI and dashboard compatibility required
- **DON'T**: Skip production parity validation - use `parity_checklist.md` religiously

## Glossary
- **Aggregate**: Consistency boundary for related domain objects
- **Value Object**: Immutable object representing a concept (Money, Price)
- **Entity**: Mutable object with identity (Order, Portfolio)
- **Domain Event**: Event representing something that happened in the domain
- **Repository**: Interface for aggregate persistence
- **Service**: Stateless operation that doesn't belong to any entity
- **Command**: Request to perform an action
- **Query**: Request for information
- **CQRS**: Command Query Responsibility Segregation pattern

## Open Decisions
- [ ] Event store implementation (SQLite vs dedicated event store)
- [ ] Dependency injection framework (manual vs container)
- [ ] Caching strategy for read models
- [ ] Error handling strategy (exceptions vs Result types)
- [ ] Performance monitoring implementation
- [ ] Security implementation details

## Architecture Principles
- **SOLID**: Single Responsibility, Open-Closed, Liskov Substitution, Interface Segregation, Dependency Inversion
- **DDD**: Domain-Driven Design with bounded contexts, aggregates, and domain events
- **Clean Architecture**: Dependency inversion with core domain independent of infrastructure
- **Event-Driven**: Domain events for loose coupling and extensibility
- **CQRS**: Separate read and write models for optimal performance

## Quality Gates
- **Test Coverage**: Minimum 90% for domain layer, 80% overall
- **Code Quality**: No cyclomatic complexity > 10
- **Performance**: No degradation in backtesting speed
- **Data Integrity**: All operations validated with real market data
- **Documentation**: All public APIs documented with examples

## Risk Mitigation
- **Breaking Changes**: Maintain compatibility layer during migration
- **Performance**: Benchmark critical paths before and after changes
- **Data Loss**: Implement comprehensive backup and rollback procedures
- **Integration Issues**: Test with real external systems
- **Complexity**: Start simple, add complexity incrementally

## Success Criteria
- All SOLID principles properly implemented
- Clean bounded contexts with proper domain modeling
- Event-driven architecture with reliable event processing
- Comprehensive test suite with real data validation
- Maintainable and extensible codebase
- No performance degradation
- Complete documentation and examples