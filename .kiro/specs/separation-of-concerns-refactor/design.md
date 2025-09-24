# Design Document

## Overview

This design document outlines a systematic approach to implement strict separation of concerns and clean architecture principles in the trading system. The focus is on creating clear boundaries between different responsibilities, eliminating mixed concerns, and establishing a maintainable architecture where each layer has a single, well-defined purpose.

## Architecture

### Clean Architecture Layers

The system will be organized into distinct layers with strict dependency rules:

```mermaid
graph TB
    subgraph "External Systems"
        UI[User Interfaces]
        DB[(Database)]
        API[External APIs]
        FS[File System]
        WEB[Web Services]
    end
    
    subgraph "Infrastructure Layer"
        INFRA[Infrastructure Services]
        CONFIG[Configuration]
        LOGGING[Logging]
        CACHE[Caching]
    end
    
    subgraph "Adapters Layer"
        PRES[Presentation Adapters]
        PERSIST[Persistence Adapters]
        EXT[External Service Adapters]
        MONITOR[Monitoring Adapters]
    end
    
    subgraph "Application Layer"
        PORTS[Ports/Interfaces]
        SERVICES[Application Services]
        USECASES[Use Cases]
        POLICIES[Application Policies]
    end
    
    subgraph "Domain Layer"
        ENTITIES[Entities]
        VALUEOBJ[Value Objects]
        DOMAINSERV[Domain Services]
        EVENTS[Domain Events]
        RULES[Business Rules]
    end
    
    %% Dependencies (arrows point inward)
    UI --> PRES
    DB --> PERSIST
    API --> EXT
    FS --> PERSIST
    WEB --> EXT
    
    INFRA --> SERVICES
    CONFIG --> SERVICES
    LOGGING --> SERVICES
    CACHE --> PERSIST
    
    PRES --> USECASES
    PERSIST --> PORTS
    EXT --> PORTS
    MONITOR --> PORTS
    
    SERVICES --> DOMAINSERV
    USECASES --> ENTITIES
    POLICIES --> RULES
    PORTS --> ENTITIES
    
    %% Internal domain dependencies
    DOMAINSERV --> ENTITIES
    DOMAINSERV --> VALUEOBJ
    EVENTS --> ENTITIES
    RULES --> VALUEOBJ
```

### Dependency Direction Rules

**Strict Inward Dependencies:**
1. **Domain Layer** → No dependencies (pure business logic)
2. **Application Layer** → Depends only on Domain Layer
3. **Adapters Layer** → Depends on Application and Domain Layers
4. **Infrastructure Layer** → Depends on all inner layers

### Separation of Concerns Matrix

```mermaid
graph LR
    subgraph "Concerns Separation"
        subgraph "Business Logic"
            BL1[Trading Rules]
            BL2[Risk Calculations]
            BL3[Portfolio Management]
            BL4[Order Validation]
        end
        
        subgraph "Data Access"
            DA1[Market Data Repository]
            DA2[Portfolio Repository]
            DA3[Order Repository]
            DA4[Configuration Repository]
        end
        
        subgraph "External Integration"
            EI1[Broker API Client]
            EI2[Market Data Feed]
            EI3[Notification Service]
            EI4[Monitoring Service]
        end
        
        subgraph "Presentation"
            PR1[REST API Controllers]
            PR2[CLI Commands]
            PR3[Dashboard Views]
            PR4[Report Generators]
        end
        
        subgraph "Infrastructure"
            IN1[Database Connections]
            IN2[Message Queues]
            IN3[Caching]
            IN4[Logging]
        end
    end
    
    %% Clear separation - no cross-cutting
    BL1 -.-> DA1
    BL2 -.-> DA2
    BL3 -.-> DA3
    BL4 -.-> DA4
    
    DA1 -.-> IN1
    DA2 -.-> IN1
    DA3 -.-> IN1
    DA4 -.-> IN1
    
    EI1 -.-> IN2
    EI2 -.-> IN2
    EI3 -.-> IN2
    EI4 -.-> IN4
```

## Component Architecture

### Domain Layer Design

**Pure Business Logic - No Dependencies**

```python
# domain/entities/portfolio.py
@dataclass(frozen=True)
class Portfolio:
    id: PortfolioId
    positions: Dict[Symbol, Position]
    cash_balance: Money
    
    def calculate_total_value(self, market_prices: Dict[Symbol, Price]) -> Money:
        # Pure business calculation - no I/O
        pass
    
    def can_place_order(self, order: Order) -> bool:
        # Business rule validation - no external dependencies
        pass

# domain/services/risk_calculator.py
class RiskCalculator:
    def calculate_portfolio_risk(self, portfolio: Portfolio, market_data: MarketData) -> RiskMetrics:
        # Pure business logic for risk calculation
        pass
    
    def validate_position_limits(self, position: Position, limits: RiskLimits) -> ValidationResult:
        # Business rule validation
        pass
```

### Application Layer Design

**Use Cases and Coordination - Depends only on Domain**

```python
# application/use_cases/place_order_use_case.py
class PlaceOrderUseCase:
    def __init__(
        self,
        portfolio_repo: PortfolioRepository,  # Abstract interface
        broker_service: BrokerService,        # Abstract interface
        risk_calculator: RiskCalculator       # Domain service
    ):
        self._portfolio_repo = portfolio_repo
        self._broker_service = broker_service
        self._risk_calculator = risk_calculator
    
    def execute(self, command: PlaceOrderCommand) -> OrderResult:
        # Orchestration logic - no business rules
        portfolio = self._portfolio_repo.get(command.portfolio_id)
        
        # Delegate to domain for business validation
        if not portfolio.can_place_order(command.order):
            raise InvalidOrderException("Order violates portfolio constraints")
        
        # Delegate to domain for risk validation
        risk_result = self._risk_calculator.validate_order_risk(command.order, portfolio)
        if not risk_result.is_valid:
            raise RiskLimitExceededException(risk_result.reason)
        
        # Delegate to adapter for external interaction
        return self._broker_service.place_order(command.order)

# application/ports/broker_service.py
class BrokerService(Protocol):
    def place_order(self, order: Order) -> OrderResult:
        pass
    
    def cancel_order(self, order_id: OrderId) -> CancelResult:
        pass
    
    def get_positions(self) -> List[Position]:
        pass
```

### Adapters Layer Design

**External System Integration - Implements Application Interfaces**

```python
# adapters/broker/interactive_brokers_adapter.py
class InteractiveBrokersAdapter(BrokerService):
    def __init__(self, config: BrokerConfig, logger: Logger):
        self._config = config
        self._logger = logger
        self._client = None
    
    def place_order(self, order: Order) -> OrderResult:
        try:
            # Infrastructure concern - API interaction
            ib_order = self._convert_to_ib_order(order)
            result = self._client.place_order(ib_order)
            
            # Log infrastructure event
            self._logger.info("Order placed", {"order_id": order.id, "result": result})
            
            # Convert back to domain model
            return self._convert_to_domain_result(result)
        
        except IBApiException as e:
            # Infrastructure exception handling
            self._logger.error("Broker API error", {"error": str(e)})
            raise BrokerServiceException(f"Failed to place order: {e}")

# adapters/persistence/duckdb_portfolio_repository.py
class DuckDBPortfolioRepository(PortfolioRepository):
    def __init__(self, connection_factory: ConnectionFactory):
        self._connection_factory = connection_factory
    
    def get(self, portfolio_id: PortfolioId) -> Portfolio:
        # Data access concern - SQL queries
        with self._connection_factory.create() as conn:
            query = """
                SELECT id, positions, cash_balance 
                FROM portfolios 
                WHERE id = ?
            """
            result = conn.execute(query, [portfolio_id.value])
            
            # Convert database model to domain model
            return self._map_to_domain(result.fetchone())
    
    def save(self, portfolio: Portfolio) -> None:
        # Data persistence concern
        with self._connection_factory.create() as conn:
            # Convert domain model to database model
            data = self._map_to_database(portfolio)
            conn.execute("INSERT OR REPLACE INTO portfolios ...", data)
```

### Infrastructure Layer Design

**Cross-cutting Concerns and System Services**

```python
# infrastructure/logging/structured_logger.py
class StructuredLogger(Logger):
    def __init__(self, config: LoggingConfig):
        self._config = config
        self._logger = self._setup_logger()
    
    def info(self, message: str, context: Dict[str, Any] = None) -> None:
        # Infrastructure concern - logging implementation
        structured_log = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": "INFO",
            "message": message,
            "context": context or {},
            "service": self._config.service_name
        }
        self._logger.info(json.dumps(structured_log))

# infrastructure/configuration/environment_config.py
class EnvironmentConfigurationProvider(ConfigurationProvider):
    def get_database_config(self) -> DatabaseConfig:
        # Infrastructure concern - environment variable reading
        return DatabaseConfig(
            host=os.getenv("DB_HOST", "localhost"),
            port=int(os.getenv("DB_PORT", "5432")),
            database=os.getenv("DB_NAME", "trading"),
            username=os.getenv("DB_USER", "trader"),
            password=os.getenv("DB_PASSWORD", "")
        )
```

## Data Flow Architecture

### Request Processing Flow

```mermaid
sequenceDiagram
    participant UI as User Interface
    participant CTRL as Controller (Adapter)
    participant UC as Use Case (Application)
    participant DS as Domain Service
    participant REPO as Repository (Port)
    participant DB as Database (Adapter)
    participant EXT as External Service (Adapter)
    
    UI->>CTRL: HTTP Request
    Note over CTRL: Input validation & conversion
    
    CTRL->>UC: Execute use case
    Note over UC: Orchestration logic
    
    UC->>REPO: Get domain data
    REPO->>DB: Query database
    DB-->>REPO: Raw data
    REPO-->>UC: Domain objects
    
    UC->>DS: Apply business rules
    Note over DS: Pure business logic
    DS-->>UC: Business result
    
    UC->>EXT: External service call
    EXT-->>UC: External result
    
    UC-->>CTRL: Use case result
    Note over CTRL: Response formatting
    CTRL-->>UI: HTTP Response
```

### Error Handling Flow

```mermaid
graph TD
    A[Request] --> B{Input Validation}
    B -->|Invalid| C[ValidationException]
    B -->|Valid| D[Use Case Execution]
    
    D --> E{Business Rules}
    E -->|Violation| F[DomainException]
    E -->|Valid| G[External Service Call]
    
    G --> H{Service Available}
    H -->|Unavailable| I[ServiceException]
    H -->|Available| J[Data Persistence]
    
    J --> K{Persistence Success}
    K -->|Failed| L[PersistenceException]
    K -->|Success| M[Success Response]
    
    C --> N[Error Handler]
    F --> N
    I --> N
    L --> N
    N --> O[Formatted Error Response]
```

## Component Separation Strategy

### Current State Analysis

**Mixed Concerns Identified:**
- Business logic mixed with database queries in service classes
- Configuration reading scattered throughout business services
- Logging statements embedded in domain calculations
- External API calls mixed with business rule validation
- Transaction management in business logic
- Presentation formatting in business services

### Target Separation

**1. Business Logic Separation**
```python
# BEFORE (Mixed Concerns)
class TradingService:
    def place_order(self, order_data: dict) -> dict:
        # Mixed: validation, business logic, persistence, external calls
        if not order_data.get('symbol'):
            return {'error': 'Invalid symbol'}
        
        conn = sqlite3.connect('trading.db')
        portfolio = conn.execute('SELECT * FROM portfolio WHERE id = ?', [order_data['portfolio_id']]).fetchone()
        
        if portfolio['cash'] < order_data['amount']:
            logger.info(f"Insufficient funds for order {order_data['id']}")
            return {'error': 'Insufficient funds'}
        
        response = requests.post('https://broker-api.com/orders', json=order_data)
        
        conn.execute('UPDATE portfolio SET cash = cash - ? WHERE id = ?', 
                    [order_data['amount'], order_data['portfolio_id']])
        conn.commit()
        
        return {'success': True, 'order_id': response.json()['id']}

# AFTER (Separated Concerns)
# Domain Layer - Pure Business Logic
class Portfolio:
    def can_place_order(self, order: Order) -> bool:
        return self.cash_balance >= order.total_cost()
    
    def place_order(self, order: Order) -> None:
        if not self.can_place_order(order):
            raise InsufficientFundsException()
        self._cash_balance -= order.total_cost()

# Application Layer - Orchestration
class PlaceOrderUseCase:
    def execute(self, command: PlaceOrderCommand) -> OrderResult:
        portfolio = self._portfolio_repo.get(command.portfolio_id)
        portfolio.place_order(command.order)
        
        broker_result = self._broker_service.place_order(command.order)
        self._portfolio_repo.save(portfolio)
        
        return OrderResult.success(broker_result.order_id)

# Adapter Layer - External Integration
class BrokerApiAdapter:
    def place_order(self, order: Order) -> BrokerResult:
        response = self._http_client.post('/orders', order.to_api_format())
        return BrokerResult.from_api_response(response)
```

**2. Data Access Separation**
```python
# BEFORE (Mixed with Business Logic)
class PortfolioService:
    def get_portfolio_value(self, portfolio_id: str) -> float:
        conn = sqlite3.connect('trading.db')
        positions = conn.execute('SELECT * FROM positions WHERE portfolio_id = ?', [portfolio_id]).fetchall()
        
        total_value = 0
        for position in positions:
            market_price = requests.get(f'https://api.market.com/price/{position["symbol"]}').json()['price']
            total_value += position['quantity'] * market_price
        
        return total_value

# AFTER (Separated)
# Domain Service - Business Logic
class PortfolioValuationService:
    def calculate_value(self, portfolio: Portfolio, market_prices: Dict[Symbol, Price]) -> Money:
        total_value = Money.zero()
        for position in portfolio.positions:
            market_price = market_prices[position.symbol]
            position_value = Money(position.quantity * market_price.amount)
            total_value += position_value
        return total_value

# Repository - Data Access
class PortfolioRepository:
    def get_positions(self, portfolio_id: PortfolioId) -> List[Position]:
        with self._connection_factory.create() as conn:
            rows = conn.execute('SELECT * FROM positions WHERE portfolio_id = ?', [portfolio_id.value])
            return [Position.from_db_row(row) for row in rows]

# External Service Adapter - Market Data
class MarketDataAdapter:
    def get_current_prices(self, symbols: List[Symbol]) -> Dict[Symbol, Price]:
        response = self._http_client.get('/prices', params={'symbols': [s.value for s in symbols]})
        return {Symbol(item['symbol']): Price(item['price']) for item in response.json()}
```

## Testing Strategy

### Layer-Specific Testing Approach

**Domain Layer Testing (Pure Unit Tests)**
```python
# tests/domain/test_portfolio.py
def test_portfolio_can_place_order_with_sufficient_funds():
    # Arrange - Pure objects, no mocking needed
    portfolio = Portfolio(
        id=PortfolioId("P001"),
        cash_balance=Money(10000),
        positions={}
    )
    order = Order(symbol=Symbol("AAPL"), quantity=100, price=Price(150))
    
    # Act - Pure business logic
    result = portfolio.can_place_order(order)
    
    # Assert - No external dependencies
    assert result is True

def test_portfolio_cannot_place_order_with_insufficient_funds():
    portfolio = Portfolio(
        id=PortfolioId("P001"),
        cash_balance=Money(1000),  # Insufficient
        positions={}
    )
    order = Order(symbol=Symbol("AAPL"), quantity=100, price=Price(150))  # Costs 15000
    
    result = portfolio.can_place_order(order)
    
    assert result is False
```

**Application Layer Testing (Integration with Real Dependencies)**
```python
# tests/application/test_place_order_use_case.py
def test_place_order_use_case_success(real_database, mock_broker_service):
    # Arrange - Real database, mocked external services
    portfolio_repo = DuckDBPortfolioRepository(real_database)
    use_case = PlaceOrderUseCase(portfolio_repo, mock_broker_service, RiskCalculator())
    
    # Setup real data
    portfolio = Portfolio(id=PortfolioId("P001"), cash_balance=Money(10000), positions={})
    portfolio_repo.save(portfolio)
    
    command = PlaceOrderCommand(
        portfolio_id=PortfolioId("P001"),
        order=Order(symbol=Symbol("AAPL"), quantity=100, price=Price(150))
    )
    
    # Act
    result = use_case.execute(command)
    
    # Assert - Verify both business logic and data persistence
    assert result.is_success
    updated_portfolio = portfolio_repo.get(PortfolioId("P001"))
    assert updated_portfolio.cash_balance == Money(8500)  # 10000 - 1500
```

**Adapter Layer Testing (Contract Tests)**
```python
# tests/adapters/test_broker_adapter_contract.py
def test_interactive_brokers_adapter_implements_broker_service_contract():
    # Arrange
    adapter = InteractiveBrokersAdapter(test_config, mock_logger)
    
    # Act & Assert - Verify contract compliance
    assert isinstance(adapter, BrokerService)
    
    # Test contract methods exist and return correct types
    order = Order(symbol=Symbol("AAPL"), quantity=100, price=Price(150))
    result = adapter.place_order(order)
    
    assert isinstance(result, OrderResult)
    assert hasattr(result, 'order_id')
    assert hasattr(result, 'status')
```

## Implementation Phases

### Phase 1: Domain Layer Purification
- Extract all business logic from mixed-concern classes
- Create pure domain entities and value objects
- Implement domain services with no external dependencies
- Establish domain events for business state changes

### Phase 2: Application Layer Establishment
- Define all port interfaces for external concerns
- Implement use cases as pure orchestration
- Create application services as thin coordinators
- Establish clear boundaries between application and domain

### Phase 3: Adapter Layer Implementation
- Implement all external service adapters
- Create repository implementations for data access
- Build presentation adapters for user interfaces
- Establish monitoring and logging adapters

### Phase 4: Infrastructure Layer Setup
- Implement configuration management
- Create connection factories and resource management
- Establish cross-cutting concern handlers
- Set up dependency injection containers

### Phase 5: Integration and Validation
- Wire all components through dependency injection
- Validate separation of concerns through testing
- Ensure no layer violations through static analysis
- Performance test to ensure separation doesn't impact performance

## Quality Assurance

### Architectural Compliance Validation

**Static Analysis Rules:**
- Domain layer cannot import from any other layer
- Application layer can only import from domain layer
- Adapters can import from application and domain layers
- Infrastructure can import from all layers but should be minimal

**Runtime Validation:**
- No database connections in domain services
- No HTTP clients in business logic
- No file I/O in domain calculations
- No environment variable access in business rules

**Testing Requirements:**
- Domain tests must run without any external dependencies
- Application tests can use real databases but mock external services
- Adapter tests must verify contract compliance
- Integration tests validate end-to-end scenarios