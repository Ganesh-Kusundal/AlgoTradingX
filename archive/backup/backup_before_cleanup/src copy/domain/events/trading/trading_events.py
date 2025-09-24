"""
Trading Bounded Context - Domain Events
Implements DDD and Event-Driven Architecture
"""

from dataclasses import dataclass, field
from typing import Dict, Any
from decimal import Decimal
from datetime import datetime
from uuid import UUID

from src.shared.events.domain_event import DomainEvent
from src.domain.value_objects import Symbol, Price, Quantity


@dataclass(frozen=True)
class OrderCreated(DomainEvent):
    """Event raised when an order is created."""
    symbol: Symbol = field()
    order_type: str = field()
    side: str = field()
    quantity: Quantity = field()
    price: Price = field()

    def __post_init__(self):
        super().__post_init__()
        object.__setattr__(self, 'aggregate_id', f"order_{self.symbol.value}")

    def to_dict(self) -> Dict[str, Any]:
        return {
            'event_id': str(self.event_id),
            'occurred_at': self.occurred_at.isoformat(),
            'event_type': self.event_type,
            'aggregate_id': self.aggregate_id,
            'version': self.version,
            'metadata': self.metadata,
            'symbol': self.symbol.value,
            'order_type': self.order_type,
            'side': self.side,
            'quantity': self.quantity.value,
            'price': str(self.price.value)
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'OrderCreated':
        return cls(
            event_id=UUID(data['event_id']),
            occurred_at=datetime.fromisoformat(data['occurred_at']),
            version=data['version'],
            metadata=data['metadata'],
            symbol=Symbol(data['symbol']),
            order_type=data['order_type'],
            side=data['side'],
            quantity=Quantity(data['quantity']),
            price=Price(Decimal(data['price']))
        )


@dataclass(frozen=True)
class OrderFilled(DomainEvent):
    """Event raised when an order is filled."""
    symbol: Symbol = field()
    quantity: Quantity = field()
    fill_price: Price = field()
    fill_time: datetime = field()

    def __post_init__(self):
        super().__post_init__()
        object.__setattr__(self, 'aggregate_id', f"order_{self.symbol.value}")

    def to_dict(self) -> Dict[str, Any]:
        return {
            'event_id': str(self.event_id),
            'occurred_at': self.occurred_at.isoformat(),
            'event_type': self.event_type,
            'aggregate_id': self.aggregate_id,
            'version': self.version,
            'metadata': self.metadata,
            'symbol': self.symbol.value,
            'quantity': self.quantity.value,
            'fill_price': str(self.fill_price.value),
            'fill_time': self.fill_time.isoformat()
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'OrderFilled':
        return cls(
            event_id=UUID(data['event_id']),
            occurred_at=datetime.fromisoformat(data['occurred_at']),
            version=data['version'],
            metadata=data['metadata'],
            symbol=Symbol(data['symbol']),
            quantity=Quantity(data['quantity']),
            fill_price=Price(Decimal(data['fill_price'])),
            fill_time=datetime.fromisoformat(data['fill_time'])
        )


@dataclass(frozen=True)
class OrderCancelled(DomainEvent):
    """Event raised when an order is cancelled."""
    symbol: Symbol = field()
    reason: str = field()

    def __post_init__(self):
        super().__post_init__()
        object.__setattr__(self, 'aggregate_id', f"order_{self.symbol.value}")

    def to_dict(self) -> Dict[str, Any]:
        return {
            'event_id': str(self.event_id),
            'occurred_at': self.occurred_at.isoformat(),
            'event_type': self.event_type,
            'aggregate_id': self.aggregate_id,
            'version': self.version,
            'metadata': self.metadata,
            'symbol': self.symbol.value,
            'reason': self.reason
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'OrderCancelled':
        return cls(
            event_id=UUID(data['event_id']),
            occurred_at=datetime.fromisoformat(data['occurred_at']),
            version=data['version'],
            metadata=data['metadata'],
            symbol=Symbol(data['symbol']),
            reason=data['reason']
        )


@dataclass(frozen=True)
class SignalGenerated(DomainEvent):
    """Event raised when a trading signal is generated."""
    symbol: Symbol = field()
    signal_type: str = field()
    strength: float = field()
    strategy_name: str = field()

    def __post_init__(self):
        super().__post_init__()
        object.__setattr__(self, 'aggregate_id', f"signal_{self.symbol.value}")

    def to_dict(self) -> Dict[str, Any]:
        return {
            'event_id': str(self.event_id),
            'occurred_at': self.occurred_at.isoformat(),
            'event_type': self.event_type,
            'aggregate_id': self.aggregate_id,
            'version': self.version,
            'metadata': self.metadata,
            'symbol': self.symbol.value,
            'signal_type': self.signal_type,
            'strength': self.strength,
            'strategy_name': self.strategy_name
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'SignalGenerated':
        return cls(
            event_id=UUID(data['event_id']),
            occurred_at=datetime.fromisoformat(data['occurred_at']),
            version=data['version'],
            metadata=data['metadata'],
            symbol=Symbol(data['symbol']),
            signal_type=data['signal_type'],
            strength=data['strength'],
            strategy_name=data['strategy_name']
        )