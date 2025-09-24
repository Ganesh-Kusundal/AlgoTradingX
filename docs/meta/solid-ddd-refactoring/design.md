# Technical Design — SOLID DDD Refactoring

## Architecture Context
This refactoring addresses critical architectural issues identified in the current AlgoTrading system:

### Current State Analysis
- **Strategy Interface Chaos**: 26+ strategy classes with inconsistent interfaces (`Strategy`, `BaseStrategy`, `StrategyInterface`, `StrategyProtocol`)
- **Portfolio Responsibility Violations**: Multiple portfolio classes (`Portfolio`, `ProductionPortfolio`, `RiskAwarePortfolio`) mixing concerns
- **Broken Event Architecture**: `EventDrivenBacktester` has incomplete event loop, `Backtest.simulate_trading()` bypasses event system
- **Mixed Bounded Contexts**: Domain objects scattered across `/core`, `/domain`, `/strategies` with unclear boundaries
- **Testing Inconsistencies**: 54 test files with mixed approaches, some using mocks instead of real data

### Target Architecture
Transform into production-ready platform with:
- **Unified Strategy Interface**: Single `BaseStrategy` protocol for all 26+ strategies
- **Separated Portfolio Concerns**: Position tracking, risk calculation, and performance metrics as separate services
- **Proper Event-Driven Architecture**: Sequential event processing (Market → Signal → Order → Fill) without lookahead bias
- **Clear Bounded Contexts**: Trading, Portfolio, Risk, MarketData domains with explicit boundaries
- **Production Parity**: Identical behavior across backtest ↔ paper ↔ live modes per `parity_checklist.md`

## Data Flow
1. **Input**: Market data flows through infrastructure adapters into domain aggregates
2. **Processing**: Domain services orchestrate business logic, publishing domain events
3. **Output**: Application services handle use cases, updating read models and external systems

## Interfaces

### Current Interface Problems & Solutions

#### Strategy Interface Unification
**Problem**: Multiple inconsistent strategy interfaces
```python
# Current chaos - 4 different strategy interfaces!
class Strategy(object):           # src/core/strategy.py
class BaseStrategy(ABC):          # src/core/unified_strategy_interface.py  
class StrategyInterface(ABC):     # src/interfaces/strategy_interface.py
class StrategyProtocol(Protocol): # src/core/unified_strategy_interface.py
```

**Solution**: Single unified interface
```python
class BaseStrategy(Protocol):
    """Unified strategy interface for all 26+ strategies"""
    def on_bar(self, bar: Bar) -> List[Signal]:
        """Process market data bar - identical across backtest/paper/live"""
    
    def on_tick(self, tick: Tick) -> List[Signal]:
        """Process tick data - for live/paper modes"""
        
    def get_parameters(self) -> StrategyParameters:
        """Get strategy configuration for optimization"""
```

#### Portfolio Responsibility Separation
**Problem**: Mixed concerns in portfolio classes
```python
# Current violation - Portfolio doing everything
class Portfolio:
    def update_fill(self, fill)           # Position tracking ✓
    def calculate_risk_metrics(self)      # Risk calculation ✗ 
    def generate_performance_report(self) # Reporting ✗
    def place_order(self, signal)         # Order management ✗
```

**Solution**: Separated responsibilities
```python
# Single Responsibility Principle compliance
class PositionTracker:
    """ONLY tracks positions and cash"""
    def update_position(self, symbol: Symbol, fill: Fill) -> None
    def get_current_positions(self) -> Dict[Symbol, Position]

class RiskCalculator:
    """ONLY calculates risk metrics"""
    def calculate_portfolio_var(self, positions: Dict[Symbol, Position]) -> Money
    def check_position_limits(self, position: Position) -> bool

class PerformanceAnalyzer:
    """ONLY analyzes performance"""
    def calculate_pnl(self, positions: Dict[Symbol, Position]) -> Money
    def generate_equity_curve(self) -> List[EquityCurvePoint]
```

### Application Layer Interfaces
```python
# Command/Query Interfaces (CQRS)
class PlaceOrderCommand:
    symbol: Symbol
    quantity: Quantity
    order_type: OrderType
    price: Optional[Price]

class GetPortfolioQuery:
    portfolio_id: PortfolioId

# Application Services (SRP Compliance)
class OrderService:
    def place_order(self, command: PlaceOrderCommand) -> OrderId
    def cancel_order(self, order_id: OrderId) -> None

class PortfolioService:
    def update_portfolio(self, command: UpdatePortfolioCommand) -> None
    def get_portfolio(self, query: GetPortfolioQuery) -> PortfolioSummary
```

### Infrastructure Layer Interfaces
```python
# Adapter Interfaces (DIP Compliance)
class MarketDataAdapter(ABC):
    def get_latest_price(self, symbol: Symbol) -> Price
    def get_historical_data(self, symbol: Symbol, date_range: DateRange) -> List[MarketData]

class BrokerAdapter(ABC):
    def place_order(self, order: Order) -> OrderConfirmation
    def cancel_order(self, order_id: OrderId) -> CancellationResult
```

## Database Schema
- **orders**: order_id, portfolio_id, symbol, quantity, price, status, created_at, updated_at
- **portfolios**: portfolio_id, name, initial_capital, created_at, updated_at
- **positions**: portfolio_id, symbol, quantity, average_price, updated_at
- **domain_events**: event_id, aggregate_id, event_type, event_data, occurred_at, version
- **read_models**: model_type, aggregate_id, data, updated_at

## Error Handling
- **Domain Exceptions**: Business rule violations (OrderAlreadyFilled, InsufficientFunds)
- **Application Exceptions**: Use case failures (OrderPlacementFailed, PortfolioNotFound)
- **Infrastructure Exceptions**: External system failures (MarketDataUnavailable, BrokerConnectionFailed)
- **Event Processing**: Dead letter queues for failed event processing
- **Retry Logic**: Exponential backoff for transient failures

## Observability
- **Logging**: Structured logging with correlation IDs for request tracing
- **Metrics**: Business metrics (orders placed, portfolio value, risk violations)
- **Tracing**: Distributed tracing across domain services
- **Health Checks**: Component health status and dependency checks

## Performance
- **Event Sourcing**: Efficient event storage and replay capabilities
- **CQRS**: Separate read/write models for optimal query performance
- **Caching**: Read model caching with invalidation on domain events
- **Batch Processing**: Bulk operations for historical data processing

## Security
- **Input Validation**: All inputs validated at domain boundaries
- **Authorization**: Role-based access control for operations
- **Audit Trail**: Complete audit log of all domain events
- **Data Encryption**: Sensitive data encrypted at rest and in transit