# Detailed Migration Plan

This document provides a detailed, actionable plan for migrating the current codebase to the new model hierarchy design.

## Phase 0: Guards & Foundation (Week 1)

### Task 1: Add Architecture Boundary Tests

**Files to Create:**
1. `tests/architecture/__init__.py` (new directory)
2. `tests/architecture/test_layer_boundaries.py`

**Implementation:**
```python
# tests/architecture/test_layer_boundaries.py
import pytest
from importlinter import contracts

def test_domain_never_imports_infrastructure():
    """Domain layer must never import from infrastructure"""
    # Use import-linter or custom script to check imports
    pass

def test_application_depends_on_domain_only():
    """Application layer should only depend on domain, not infrastructure"""
    pass
```

### Task 2: Replace Floats with Decimal

**Files to Modify:**
1. `src/shared/value_objects/portfolio/money.py`
2. `src/shared/value_objects/portfolio/price.py`
3. `src/shared/value_objects/portfolio/quantity.py`
4. All domain entity files that use float

**Implementation:**
```python
# Example for money.py
from decimal import Decimal
from pydantic import BaseModel

class Money(BaseModel):
    amount: Decimal  # Changed from float to Decimal
    currency: str = "INR"
```

### Task 3: Implement Event Envelope Infrastructure

**Files to Create:**
1. `src/shared/events/event_envelope.py`
2. `src/shared/events/base_events.py`

**Implementation:**
```python
# src/shared/events/event_envelope.py
from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, Any
import uuid

@dataclass(frozen=True)
class EventEnvelope:
    event_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    event_type: str
    source: str
    occurred_at: datetime
    correlation_id: str
    causation_id: str
    schema_version: int
    payload: Dict[str, Any]
```

## Phase 1: Aggregate Roots & Invariants (Week 2-3)

### Task 1: Implement Order Aggregate with State Machine

**Files to Modify:**
1. `src/domain/entities/trading/order.py`

**Implementation:**
```python
# src/domain/entities/trading/order.py
from enum import Enum
from dataclasses import dataclass, field
from typing import Optional, Set
from src.shared.value_objects.portfolio.quantity import Quantity
from src.shared.value_objects.portfolio.price import Price
from src.shared.value_objects.identifiers import OrderId, SymbolId

class OrderState(Enum):
    NEW = "NEW"
    ACKNOWLEDGED = "ACK"
    PARTIALLY_FILLED = "PARTIAL"
    FILLED = "FILLED"
    CANCELLED = "CANCELLED"
    REJECTED = "REJECTED"

@dataclass
class Order:
    order_id: OrderId
    symbol_id: SymbolId
    side: str  # Should use enum
    quantity: Quantity
    price: Optional[Price]
    order_type: str  # Should use enum
    state: OrderState = OrderState.NEW
    filled_quantity: Quantity = field(default_factory=lambda: Quantity(0))
    average_fill_price: Optional[Price] = None
    risk_approvals: Set[str] = field(default_factory=set)
    
    def apply_fill(self, fill: 'Fill') -> None:
        # State machine enforcement
        assert self.state in {OrderState.ACKNOWLEDGED, OrderState.PARTIALLY_FILLED}
        assert self.filled_quantity.value + fill.quantity.value <= self.quantity.value
        
        # Update state
        self.filled_quantity = Quantity(self.filled_quantity.value + fill.quantity.value)
        self.state = (OrderState.FILLED if self.filled_quantity.value == self.quantity.value 
                     else OrderState.PARTIALLY_FILLED)
```

### Task 2: Implement Portfolio Aggregate with Exposure Limits

**Files to Modify:**
1. `src/domain/entities/portfolio/portfolio.py`

**Implementation:**
```python
# src/domain/entities/portfolio/portfolio.py
from dataclasses import dataclass, field
from typing import Dict
from src.shared.value_objects.portfolio.money import Money
from src.shared.value_objects.identifiers import PortfolioId, AccountId, SymbolId
from src.domain.entities.portfolio.position import Position

@dataclass
class Portfolio:
    portfolio_id: PortfolioId
    account_id: AccountId
    positions: Dict[SymbolId, Position] = field(default_factory=dict)
    cash_balance: Money = field(default_factory=lambda: Money("100000"))
    margin_used: Money = field(default_factory=lambda: Money("0"))
    
    def total_exposure(self) -> Money:
        """Calculate total portfolio exposure"""
        total = Money("0")
        for position in self.positions.values():
            total += position.market_value()
        return total
    
    def validate_exposure_limit(self, limit: Money) -> bool:
        """Portfolio exposure cannot exceed limit"""
        return self.total_exposure().amount <= limit.amount
```

### Task 3: Implement Risk Profile Aggregate with Authorization

**Files to Create:**
1. `src/domain/entities/risk/risk_profile.py`
2. `src/domain/entities/risk/risk_limits.py`

**Implementation:**
```python
# src/domain/entities/risk/risk_profile.py
from dataclasses import dataclass, field
from typing import Dict, List
from src.shared.value_objects.identifiers import RiskProfileId, StrategyId, SymbolId
from src.domain.entities.risk.risk_limits import StrategyRiskLimit, SymbolRiskLimit, GlobalRiskLimit
from src.domain.entities.risk.circuit_breaker import CircuitBreaker

@dataclass
class RiskProfile:
    profile_id: RiskProfileId
    strategy_limits: Dict[StrategyId, StrategyRiskLimit] = field(default_factory=dict)
    symbol_limits: Dict[SymbolId, SymbolRiskLimit] = field(default_factory=dict)
    global_limits: GlobalRiskLimit = field(default_factory=GlobalRiskLimit)
    circuit_breakers: List[CircuitBreaker] = field(default_factory=list)
    
    def authorize_order(self, order_draft: 'OrderDraft', 
                       current_portfolio: 'Portfolio') -> 'RiskDecision':
        """Authoritative pre-trade risk check"""
        # Implementation details...
        pass
```

## Phase 2: Risk as Authoritative Gate (Week 4)

### Task 1: Implement RiskGuardPort Interface

**Files to Modify:**
1. `src/application/ports/risk_management_port.py`

**Implementation:**
```python
# src/application/ports/risk_management_port.py
from abc import ABC, abstractmethod
from src.domain.entities.risk.risk_decision import RiskDecision
from src.shared.value_objects.order_draft import OrderDraft

class RiskGuardPort(ABC):
    @abstractmethod
    def authorize(self, order_draft: OrderDraft) -> RiskDecision:
        pass
```

### Task 2: Implement Mandatory Risk Flow for Order Placement

**Files to Create:**
1. `src/application/use_cases/trading/place_order.py`

**Implementation:**
```python
# src/application/use_cases/trading/place_order.py
from src.application.ports.risk_management_port import RiskGuardPort
from src.application.ports.broker_port import OrdersPort
from src.shared.value_objects.order_draft import OrderDraft
from src.shared.exceptions.domain_exceptions import RiskRejectionError

class PlaceOrder:
    def __init__(self, risk_guard: RiskGuardPort, orders_port: OrdersPort):
        self.risk_guard = risk_guard
        self.orders_port = orders_port
    
    def __call__(self, order_draft: OrderDraft):
        decision = self.risk_guard.authorize(order_draft)
        if not decision.is_approved:
            raise RiskRejectionError(decision.rejection_reason)
        return self.orders_port.place(order_draft)
```

## Phase 3: Split Fat Interfaces (Week 5)

### Task 1: Split Broker Gateway into Focused Ports

**Files to Create:**
1. `src/application/ports/broker/orders_port.py`
2. `src/application/ports/broker/fills_port.py`
3. `src/application/ports/broker/positions_port.py`

**Implementation:**
```python
# src/application/ports/broker/orders_port.py
from abc import ABC, abstractmethod
from src.shared.value_objects.order_draft import OrderDraft
from src.shared.value_objects.identifiers import OrderId

class OrdersPort(ABC):
    @abstractmethod
    def place(self, order_draft: OrderDraft) -> OrderId:
        pass
    
    @abstractmethod
    def cancel(self, order_id: OrderId) -> bool:
        pass

# src/application/ports/broker/fills_port.py
from abc import ABC, abstractmethod
from typing import AsyncIterator
from src.domain.entities.trading.fill import Fill

class FillsPort(ABC):
    @abstractmethod
    def subscribe_fills(self) -> AsyncIterator[Fill]:
        pass

# src/application/ports/broker/positions_port.py
from abc import ABC, abstractmethod
from typing import List
from src.domain.entities.portfolio.position import Position

class PositionsPort(ABC):
    @abstractmethod
    def get_positions(self) -> List[Position]:
        pass
```

## Phase 4: Execution Policies & Backtest Parity (Week 6-7)

### Task 1: Implement Execution Policy Value Objects

**Files to Create:**
1. `src/domain/value_objects/trading/fill_policy.py`
2. `src/domain/value_objects/trading/latency_model.py`

**Implementation:**
```python
# src/domain/value_objects/trading/fill_policy.py
from dataclasses import dataclass, field
from typing import Optional
from src.shared.value_objects.portfolio.quantity import Quantity

@dataclass(frozen=True)
class FillPolicy:
    allow_partial_fills: bool = True
    min_fill_quantity: Optional[Quantity] = None
    slippage_model: 'SlippageModel' = field(default_factory=lambda: NoSlippage())
    latency_model: 'LatencyModel' = field(default_factory=lambda: ZeroLatency())

# src/domain/value_objects/trading/latency_model.py
from dataclasses import dataclass

@dataclass(frozen=True)
class LatencyModel:
    order_ack_delay_ms: int = 50
    fill_delay_ms: int = 100
```

## Phase 5: Event Infrastructure & Outbox (Week 8)

### Task 1: Implement Outbox Table

**Files to Create:**
1. `src/infrastructure/persistence/outbox_table.py`

**Implementation:**
```python
# src/infrastructure/persistence/outbox_table.py
# SQL schema for event outbox
"""
CREATE TABLE event_outbox (
    event_id UUID PRIMARY KEY,
    event_type VARCHAR NOT NULL,
    payload JSONB NOT NULL,
    published_at TIMESTAMP,
    correlation_id UUID NOT NULL
);
"""
```

### Task 2: Implement Transactional Event Publishing

**Files to Create:**
1. `src/infrastructure/events/outbox_publisher.py`

**Implementation:**
```python
# src/infrastructure/events/outbox_publisher.py
from src.shared.events.event_envelope import EventEnvelope

class OutboxPublisher:
    def publish(self, event: EventEnvelope) -> None:
        # Store in outbox within same transaction
        # Background process publishes to external systems
        pass
```

## Phase 6: Time & Session Discipline (Week 9)

### Task 1: Implement Session Calendar

**Files to Create:**
1. `src/domain/value_objects/market_data/session_calendar.py`

**Implementation:**
```python
# src/domain/value_objects/market_data/session_calendar.py
from dataclasses import dataclass
from datetime import datetime

@dataclass
class SessionCalendar:
    def is_trading_time(self, timestamp: datetime) -> bool:
        # NSE trading hours: 09:15-15:30 IST
        # Handle holidays, pre-open, post-close
        pass
```

## Phase 7: Performance & Streaming (Week 10)

### Task 1: Implement Backpressure Configuration

**Files to Create:**
1. `src/domain/value_objects/strategy/backpressure.py`

**Implementation:**
```python
# src/domain/value_objects/strategy/backpressure.py
from dataclasses import dataclass

@dataclass(frozen=True)
class BackpressureConfig:
    max_symbols_observed: int = 50
    max_signals_per_minute: int = 10
    buffer_size: int = 1000
```

## Final Validation (Week 11)

### Task 1: Verify RiskGuard Flow

**Files to Create:**
1. `tests/integration/test_risk_authorization_flow.py`

**Implementation:**
```python
# tests/integration/test_risk_authorization_flow.py
def test_order_flows_through_risk_guard():
    """Test that all orders must pass through RiskGuard"""
    # Implementation details...
    pass
```

This detailed plan provides specific file changes and implementations for each phase of the migration.