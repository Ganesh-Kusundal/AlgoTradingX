# Implementation Plan

- [x] 1. Establish domain layer purity
  - Create pure domain entities in `src/domain/entities/` with no external dependencies
  - Extract business logic from `core/portfolio_separated.py` into pure `Portfolio` entity
  - Extract business logic from `core/production_portfolio.py` into domain services
  - Create `RiskCalculator` domain service with pure business rule validation
  - Ensure all domain classes contain only business logic with no I/O operations
  - _Requirements: 1.1, 1.4, 7.1, 7.4_

- [x] 2. Extract data access concerns from business logic
  - Create abstract repository interfaces in `application/ports/`
  - Move all SQL queries from business services to repository implementations in `adapters/persistence/`
  - Extract database connection logic from `core/duckdb_data_handler.py` to infrastructure layer
  - Create `PortfolioRepository`, `OrderRepository`, and `MarketDataRepository` interfaces
  - Implement repository adapters that convert between domain objects and database models
  - _Requirements: 2.1, 2.2, 2.3, 2.4_

- [x] 3. Separate external service integration from business logic
  - Create abstract service interfaces for external systems in `application/ports/`
  - Move broker API calls from business logic to `BrokerServiceAdapter` in `adapters/broker/`
  - Extract market data API calls to `MarketDataServiceAdapter` in `adapters/data/`
  - Create notification service adapter for external communication
  - Ensure business logic depends only on abstract interfaces, not concrete implementations
  - _Requirements: 4.1, 4.2, 4.3, 4.4_

- [x] 4. Extract presentation concerns from business services
  - Move HTTP response formatting from business services to controller adapters
  - Create presentation models separate from domain models in `adapters/presentation/`
  - Extract CLI command handling from business logic to command adapters
  - Create report generation adapters that format domain data for presentation
  - Ensure business logic returns domain objects, not formatted responses
  - _Requirements: 3.1, 3.2, 3.3, 3.4_

- [x] 5. Separate configuration concerns from business logic
  - Create `ConfigurationProvider` interface in `application/ports/`
  - Move all environment variable access to `EnvironmentConfigurationAdapter` in `infrastructure/`
  - Extract configuration file reading from business services to configuration adapters
  - Inject configuration through dependency injection rather than direct access
  - Create typed configuration classes that validate settings at startup
  - _Requirements: 5.1, 5.2, 5.3, 5.4_

- [ ] 6. Extract logging and monitoring concerns
  - Create abstract `Logger` and `MetricsCollector` interfaces in `application/ports/`
  - Move logging statements from domain services to application layer event handlers
  - Create structured logging adapter in `infrastructure/logging/`
  - Implement metrics collection adapter for monitoring business operations
  - Use domain events to trigger logging rather than embedding log calls in business logic
  - _Requirements: 6.1, 6.2, 6.3, 6.4_

- [ ] 7. Implement proper error handling separation
  - Create domain-specific exceptions in `domain/exceptions.py` for business rule violations
  - Create application exceptions in `application/exceptions.py` for use case failures
  - Create adapter exceptions in `adapters/exceptions.py` for infrastructure failures
  - Implement error translation at adapter boundaries to convert infrastructure errors to business errors
  - Ensure domain layer only throws business-meaningful exceptions
  - _Requirements: 7.1, 7.2, 7.3, 7.4_

- [ ] 8. Separate validation concerns by layer
  - Implement input validation in presentation adapters for user input sanitization
  - Create business validation in domain services for business rule enforcement
  - Add data integrity validation in persistence adapters before database operations
  - Ensure each layer validates only concerns appropriate to its responsibility
  - Create validation result objects that can be composed across layers
  - _Requirements: 8.1, 8.2, 8.3, 8.4_

- [ ] 9. Extract transaction and concurrency concerns
  - Create `TransactionManager` interface in `application/ports/`
  - Move transaction management from business services to infrastructure adapters
  - Implement database transaction handling in persistence layer
  - Create concurrency control mechanisms in infrastructure layer
  - Ensure business logic focuses on business outcomes, not transaction mechanics
  - _Requirements: 9.1, 9.2, 9.3, 9.4_

- [ ] 10. Separate security concerns from business logic
  - Create `SecurityService` interface in `application/ports/` for authentication/authorization
  - Move security checks from business services to security adapters
  - Implement authentication adapter that validates user credentials
  - Create authorization adapter that checks user permissions
  - Ensure business logic assumes security has been validated at application boundaries
  - _Requirements: 10.1, 10.2, 10.3, 10.4_

- [ ] 11. Create application use cases for orchestration
  - Implement `PlaceOrderUseCase` that orchestrates portfolio, risk, and broker services
  - Create `CalculatePortfolioValueUseCase` that coordinates data retrieval and business calculations
  - Implement `ExecuteBacktestUseCase` that orchestrates market data, strategy, and result services
  - Ensure use cases contain only orchestration logic, delegating all business rules to domain services
  - Create command and query objects for use case inputs and outputs
  - _Requirements: 1.1, 2.1, 3.1, 4.1_

- [ ] 12. Implement dependency injection container
  - Create composition root in `apps/` directory for wiring dependencies
  - Implement dependency injection container that resolves all interface implementations
  - Configure container to inject concrete adapters for abstract interfaces
  - Ensure no business logic directly instantiates infrastructure components
  - Create factory methods for complex object construction
  - _Requirements: 5.1, 5.4, 9.1, 10.1_

- [ ] 13. Create layer-specific test suites
  - Write pure unit tests for domain layer with no external dependencies or mocking
  - Create integration tests for application layer using real databases but mocked external services
  - Implement contract tests for adapter layer to verify interface compliance
  - Add end-to-end tests that validate complete separation of concerns
  - Ensure domain tests can run in isolation without any infrastructure setup
  - _Requirements: 1.4, 2.4, 3.4, 4.4, 6.4_

- [ ] 14. Establish architectural compliance validation
  - Configure import-linter to enforce layer dependency rules
  - Add static analysis rules to prevent domain layer from importing external libraries
  - Create architectural tests that verify no business logic contains infrastructure code
  - Implement runtime checks to ensure proper separation during execution
  - Add CI pipeline validation to catch separation violations before merge
  - _Requirements: 1.1, 1.4, 7.4, 8.4_

- [ ] 15. Validate complete separation of concerns
  - Run comprehensive test suite to ensure all layers work together correctly
  - Verify domain layer contains only pure business logic with no external dependencies
  - Confirm application layer properly orchestrates without containing business rules
  - Validate adapter layer correctly implements all interface contracts
  - Ensure infrastructure layer provides cross-cutting concerns without business logic
  - _Requirements: 1.1, 2.1, 3.1, 4.1, 5.1, 6.1, 7.1, 8.1, 9.1, 10.1_