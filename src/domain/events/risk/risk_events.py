"""
Risk Bounded Context - Domain Events
Implements DDD and Event-Driven Architecture
"""

from dataclasses import dataclass, field
from typing import Dict, Any
from decimal import Decimal
from datetime import datetime
from uuid import UUID

from src.shared.events.domain_event import DomainEvent
from src.domain.value_objects import Symbol, Money


@dataclass(frozen=True)
class RiskLimitExceeded(DomainEvent):
    """Event raised when a risk limit is exceeded."""
    risk_type: str
    current_value: Decimal
    limit_value: Decimal
    portfolio_id: str
    symbol: Symbol = None
    aggregate_id: str = field(init=False)

    def __post_init__(self):
        super().__post_init__()
        object.__setattr__(self, 'aggregate_id', f"risk_{self.portfolio_id}")

    def to_dict(self) -> Dict[str, Any]:
        return {
            'event_id': str(self.event_id),
            'occurred_at': self.occurred_at.isoformat(),
            'event_type': self.event_type,
            'aggregate_id': self.aggregate_id,
            'version': self.version,
            'metadata': self.metadata,
            'risk_type': self.risk_type,
            'current_value': str(self.current_value),
            'limit_value': str(self.limit_value),
            'portfolio_id': self.portfolio_id,
            'symbol': self.symbol.value if self.symbol else None
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'RiskLimitExceeded':
        return cls(
            event_id=UUID(data['event_id']),
            occurred_at=datetime.fromisoformat(data['occurred_at']),
            version=data['version'],
            metadata=data['metadata'],
            risk_type=data['risk_type'],
            current_value=Decimal(data['current_value']),
            limit_value=Decimal(data['limit_value']),
            portfolio_id=data['portfolio_id'],
            symbol=Symbol(data['symbol']) if data.get('symbol') else None
        )


@dataclass(frozen=True)
class RiskAlertTriggered(DomainEvent):
    """Event raised when a risk alert is triggered."""
    alert_type: str
    severity: str  # LOW, MEDIUM, HIGH, CRITICAL
    message: str
    portfolio_id: str
    aggregate_id: str = field(init=False)

    def __post_init__(self):
        super().__post_init__()
        object.__setattr__(self, 'aggregate_id', f"risk_{self.portfolio_id}")

    def to_dict(self) -> Dict[str, Any]:
        return {
            'event_id': str(self.event_id),
            'occurred_at': self.occurred_at.isoformat(),
            'event_type': self.event_type,
            'aggregate_id': self.aggregate_id,
            'version': self.version,
            'metadata': self.metadata,
            'alert_type': self.alert_type,
            'severity': self.severity,
            'message': self.message,
            'portfolio_id': self.portfolio_id
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'RiskAlertTriggered':
        return cls(
            event_id=UUID(data['event_id']),
            occurred_at=datetime.fromisoformat(data['occurred_at']),
            version=data['version'],
            metadata=data['metadata'],
            alert_type=data['alert_type'],
            severity=data['severity'],
            message=data['message'],
            portfolio_id=data['portfolio_id']
        )


@dataclass(frozen=True)
class RiskMetricsUpdated(DomainEvent):
    """Event raised when risk metrics are updated."""
    portfolio_id: str
    var_95: Money
    var_99: Money
    max_drawdown: Money
    sharpe_ratio: Decimal
    aggregate_id: str = field(init=False)

    def __post_init__(self):
        super().__post_init__()
        object.__setattr__(self, 'aggregate_id', f"risk_{self.portfolio_id}")

    def to_dict(self) -> Dict[str, Any]:
        return {
            'event_id': str(self.event_id),
            'occurred_at': self.occurred_at.isoformat(),
            'event_type': self.event_type,
            'aggregate_id': self.aggregate_id,
            'version': self.version,
            'metadata': self.metadata,
            'portfolio_id': self.portfolio_id,
            'var_95': str(self.var_95.value),
            'var_99': str(self.var_99.value),
            'max_drawdown': str(self.max_drawdown.value),
            'sharpe_ratio': str(self.sharpe_ratio)
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'RiskMetricsUpdated':
        return cls(
            event_id=UUID(data['event_id']),
            occurred_at=datetime.fromisoformat(data['occurred_at']),
            version=data['version'],
            metadata=data['metadata'],
            portfolio_id=data['portfolio_id'],
            var_95=Money(Decimal(data['var_95'])),
            var_99=Money(Decimal(data['var_99'])),
            max_drawdown=Money(Decimal(data['max_drawdown'])),
            sharpe_ratio=Decimal(data['sharpe_ratio'])
        )


@dataclass(frozen=True)
class CircuitBreakerTriggered(DomainEvent):
    """Event raised when circuit breaker is triggered."""
    breaker_type: str
    trigger_reason: str
    portfolio_id: str
    duration_minutes: int
    aggregate_id: str = field(init=False)

    def __post_init__(self):
        super().__post_init__()
        object.__setattr__(self, 'aggregate_id', f"risk_{self.portfolio_id}")

    def to_dict(self) -> Dict[str, Any]:
        return {
            'event_id': str(self.event_id),
            'occurred_at': self.occurred_at.isoformat(),
            'event_type': self.event_type,
            'aggregate_id': self.aggregate_id,
            'version': self.version,
            'metadata': self.metadata,
            'breaker_type': self.breaker_type,
            'trigger_reason': self.trigger_reason,
            'portfolio_id': self.portfolio_id,
            'duration_minutes': self.duration_minutes
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'CircuitBreakerTriggered':
        return cls(
            event_id=UUID(data['event_id']),
            occurred_at=datetime.fromisoformat(data['occurred_at']),
            version=data['version'],
            metadata=data['metadata'],
            breaker_type=data['breaker_type'],
            trigger_reason=data['trigger_reason'],
            portfolio_id=data['portfolio_id'],
            duration_minutes=data['duration_minutes']
        )