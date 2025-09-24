"""
Simple Risk Events - DDD Implementation
Simplified event structure to avoid dataclass inheritance issues
"""

from dataclasses import dataclass, field
from typing import Dict, Any, Optional
from decimal import Decimal
from datetime import datetime
from uuid import UUID, uuid4

from src.domain.value_objects import Symbol, Money


@dataclass(frozen=True)
class RiskLimitExceeded:
    """Event raised when a risk limit is exceeded."""
    risk_type: str
    current_value: Decimal
    limit_value: Decimal
    portfolio_id: str
    symbol: Optional[Symbol] = None
    event_id: UUID = field(default_factory=uuid4)
    occurred_at: datetime = field(default_factory=datetime.utcnow)
    event_type: str = field(default="RiskLimitExceeded")
    aggregate_id: str = field(init=False)

    def __post_init__(self):
        object.__setattr__(self, 'aggregate_id', f"risk_{self.portfolio_id}")

    def to_dict(self) -> Dict[str, Any]:
        return {
            'event_id': str(self.event_id),
            'occurred_at': self.occurred_at.isoformat(),
            'event_type': self.event_type,
            'aggregate_id': self.aggregate_id,
            'risk_type': self.risk_type,
            'current_value': str(self.current_value),
            'limit_value': str(self.limit_value),
            'portfolio_id': self.portfolio_id,
            'symbol': self.symbol.value if self.symbol else None
        }


@dataclass(frozen=True)
class RiskAlertTriggered:
    """Event raised when a risk alert is triggered."""
    alert_type: str
    severity: str  # LOW, MEDIUM, HIGH, CRITICAL
    message: str
    portfolio_id: str
    event_id: UUID = field(default_factory=uuid4)
    occurred_at: datetime = field(default_factory=datetime.utcnow)
    event_type: str = field(default="RiskAlertTriggered")
    aggregate_id: str = field(init=False)

    def __post_init__(self):
        object.__setattr__(self, 'aggregate_id', f"risk_{self.portfolio_id}")

    def to_dict(self) -> Dict[str, Any]:
        return {
            'event_id': str(self.event_id),
            'occurred_at': self.occurred_at.isoformat(),
            'event_type': self.event_type,
            'aggregate_id': self.aggregate_id,
            'alert_type': self.alert_type,
            'severity': self.severity,
            'message': self.message,
            'portfolio_id': self.portfolio_id
        }


@dataclass(frozen=True)
class RiskMetricsUpdated:
    """Event raised when risk metrics are updated."""
    portfolio_id: str
    var_95: Money
    var_99: Money
    max_drawdown: Money
    sharpe_ratio: Decimal
    event_id: UUID = field(default_factory=uuid4)
    occurred_at: datetime = field(default_factory=datetime.utcnow)
    event_type: str = field(default="RiskMetricsUpdated")
    aggregate_id: str = field(init=False)

    def __post_init__(self):
        object.__setattr__(self, 'aggregate_id', f"risk_{self.portfolio_id}")

    def to_dict(self) -> Dict[str, Any]:
        return {
            'event_id': str(self.event_id),
            'occurred_at': self.occurred_at.isoformat(),
            'event_type': self.event_type,
            'aggregate_id': self.aggregate_id,
            'portfolio_id': self.portfolio_id,
            'var_95': str(self.var_95.value),
            'var_99': str(self.var_99.value),
            'max_drawdown': str(self.max_drawdown.value),
            'sharpe_ratio': str(self.sharpe_ratio)
        }


@dataclass(frozen=True)
class CircuitBreakerTriggered:
    """Event raised when circuit breaker is triggered."""
    breaker_type: str
    trigger_reason: str
    portfolio_id: str
    duration_minutes: int
    event_id: UUID = field(default_factory=uuid4)
    occurred_at: datetime = field(default_factory=datetime.utcnow)
    event_type: str = field(default="CircuitBreakerTriggered")
    aggregate_id: str = field(init=False)

    def __post_init__(self):
        object.__setattr__(self, 'aggregate_id', f"risk_{self.portfolio_id}")

    def to_dict(self) -> Dict[str, Any]:
        return {
            'event_id': str(self.event_id),
            'occurred_at': self.occurred_at.isoformat(),
            'event_type': self.event_type,
            'aggregate_id': self.aggregate_id,
            'breaker_type': self.breaker_type,
            'trigger_reason': self.trigger_reason,
            'portfolio_id': self.portfolio_id,
            'duration_minutes': self.duration_minutes
        }