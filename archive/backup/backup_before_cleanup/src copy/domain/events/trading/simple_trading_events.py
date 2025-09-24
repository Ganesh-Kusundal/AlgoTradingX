"""
Simple Trading Events - DDD Implementation
Simplified event structure to avoid dataclass inheritance issues
"""

from dataclasses import dataclass, field
from typing import Dict, Any
from decimal import Decimal
from datetime import datetime
from uuid import UUID, uuid4

from src.domain.value_objects import Symbol, Price, Quantity


@dataclass(frozen=True)
class OrderCreated:
    """Event raised when an order is created."""
    symbol: Symbol
    order_type: str
    side: str
    quantity: Quantity
    price: Price
    event_id: UUID = field(default_factory=uuid4)
    occurred_at: datetime = field(default_factory=datetime.utcnow)
    event_type: str = field(default="OrderCreated")
    aggregate_id: str = field(init=False)

    def __post_init__(self):
        object.__setattr__(self, 'aggregate_id', f"order_{self.symbol.value}")

    def to_dict(self) -> Dict[str, Any]:
        return {
            'event_id': str(self.event_id),
            'occurred_at': self.occurred_at.isoformat(),
            'event_type': self.event_type,
            'aggregate_id': self.aggregate_id,
            'symbol': self.symbol.value,
            'order_type': self.order_type,
            'side': self.side,
            'quantity': self.quantity.value,
            'price': str(self.price.value)
        }


@dataclass(frozen=True)
class OrderFilled:
    """Event raised when an order is filled."""
    symbol: Symbol
    quantity: Quantity
    fill_price: Price
    fill_time: datetime
    event_id: UUID = field(default_factory=uuid4)
    occurred_at: datetime = field(default_factory=datetime.utcnow)
    event_type: str = field(default="OrderFilled")
    aggregate_id: str = field(init=False)

    def __post_init__(self):
        object.__setattr__(self, 'aggregate_id', f"order_{self.symbol.value}")

    def to_dict(self) -> Dict[str, Any]:
        return {
            'event_id': str(self.event_id),
            'occurred_at': self.occurred_at.isoformat(),
            'event_type': self.event_type,
            'aggregate_id': self.aggregate_id,
            'symbol': self.symbol.value,
            'quantity': self.quantity.value,
            'fill_price': str(self.fill_price.value),
            'fill_time': self.fill_time.isoformat()
        }


@dataclass(frozen=True)
class OrderCancelled:
    """Event raised when an order is cancelled."""
    symbol: Symbol
    reason: str
    event_id: UUID = field(default_factory=uuid4)
    occurred_at: datetime = field(default_factory=datetime.utcnow)
    event_type: str = field(default="OrderCancelled")
    aggregate_id: str = field(init=False)

    def __post_init__(self):
        object.__setattr__(self, 'aggregate_id', f"order_{self.symbol.value}")

    def to_dict(self) -> Dict[str, Any]:
        return {
            'event_id': str(self.event_id),
            'occurred_at': self.occurred_at.isoformat(),
            'event_type': self.event_type,
            'aggregate_id': self.aggregate_id,
            'symbol': self.symbol.value,
            'reason': self.reason
        }