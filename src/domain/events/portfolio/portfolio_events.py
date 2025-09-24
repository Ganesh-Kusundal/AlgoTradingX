"""
Portfolio Bounded Context - Domain Events
Implements DDD and Event-Driven Architecture
"""

from dataclasses import dataclass, field
from typing import Dict, Any
from decimal import Decimal
from datetime import datetime
from uuid import UUID

from src.shared.events.domain_event import DomainEvent
from src.domain.value_objects import Symbol, Price, Quantity, Money


@dataclass(frozen=True)
class PositionOpened(DomainEvent):
    """Event raised when a new position is opened."""
    symbol: Symbol
    quantity: Quantity
    entry_price: Price
    portfolio_id: str
    aggregate_id: str = field(init=False)

    def __post_init__(self):
        super().__post_init__()
        object.__setattr__(self, 'aggregate_id', f"portfolio_{self.portfolio_id}")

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
            'entry_price': str(self.entry_price.value),
            'portfolio_id': self.portfolio_id
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'PositionOpened':
        return cls(
            event_id=UUID(data['event_id']),
            occurred_at=datetime.fromisoformat(data['occurred_at']),
            version=data['version'],
            metadata=data['metadata'],
            symbol=Symbol(data['symbol']),
            quantity=Quantity(data['quantity']),
            entry_price=Price(Decimal(data['entry_price'])),
            portfolio_id=data['portfolio_id']
        )


@dataclass(frozen=True)
class PositionClosed(DomainEvent):
    """Event raised when a position is closed."""
    symbol: Symbol
    quantity: Quantity
    exit_price: Price
    portfolio_id: str
    pnl: Money
    aggregate_id: str = field(init=False)

    def __post_init__(self):
        super().__post_init__()
        object.__setattr__(self, 'aggregate_id', f"portfolio_{self.portfolio_id}")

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
            'exit_price': str(self.exit_price.value),
            'portfolio_id': self.portfolio_id,
            'pnl': str(self.pnl.value)
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'PositionClosed':
        return cls(
            event_id=UUID(data['event_id']),
            occurred_at=datetime.fromisoformat(data['occurred_at']),
            version=data['version'],
            metadata=data['metadata'],
            symbol=Symbol(data['symbol']),
            quantity=Quantity(data['quantity']),
            exit_price=Price(Decimal(data['exit_price'])),
            portfolio_id=data['portfolio_id'],
            pnl=Money(Decimal(data['pnl']))
        )


@dataclass(frozen=True)
class PositionUpdated(DomainEvent):
    """Event raised when a position is updated."""
    symbol: Symbol
    new_quantity: Quantity
    new_average_price: Price
    portfolio_id: str
    aggregate_id: str = field(init=False)

    def __post_init__(self):
        super().__post_init__()
        object.__setattr__(self, 'aggregate_id', f"portfolio_{self.portfolio_id}")

    def to_dict(self) -> Dict[str, Any]:
        return {
            'event_id': str(self.event_id),
            'occurred_at': self.occurred_at.isoformat(),
            'event_type': self.event_type,
            'aggregate_id': self.aggregate_id,
            'version': self.version,
            'metadata': self.metadata,
            'symbol': self.symbol.value,
            'new_quantity': self.new_quantity.value,
            'new_average_price': str(self.new_average_price.value),
            'portfolio_id': self.portfolio_id
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'PositionUpdated':
        return cls(
            event_id=UUID(data['event_id']),
            occurred_at=datetime.fromisoformat(data['occurred_at']),
            version=data['version'],
            metadata=data['metadata'],
            symbol=Symbol(data['symbol']),
            new_quantity=Quantity(data['new_quantity']),
            new_average_price=Price(Decimal(data['new_average_price'])),
            portfolio_id=data['portfolio_id']
        )


@dataclass(frozen=True)
class PortfolioValueUpdated(DomainEvent):
    """Event raised when portfolio value is updated."""
    portfolio_id: str
    total_value: Money
    cash_balance: Money
    positions_value: Money
    aggregate_id: str = field(init=False)

    def __post_init__(self):
        super().__post_init__()
        object.__setattr__(self, 'aggregate_id', f"portfolio_{self.portfolio_id}")

    def to_dict(self) -> Dict[str, Any]:
        return {
            'event_id': str(self.event_id),
            'occurred_at': self.occurred_at.isoformat(),
            'event_type': self.event_type,
            'aggregate_id': self.aggregate_id,
            'version': self.version,
            'metadata': self.metadata,
            'portfolio_id': self.portfolio_id,
            'total_value': str(self.total_value.value),
            'cash_balance': str(self.cash_balance.value),
            'positions_value': str(self.positions_value.value)
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'PortfolioValueUpdated':
        return cls(
            event_id=UUID(data['event_id']),
            occurred_at=datetime.fromisoformat(data['occurred_at']),
            version=data['version'],
            metadata=data['metadata'],
            portfolio_id=data['portfolio_id'],
            total_value=Money(Decimal(data['total_value'])),
            cash_balance=Money(Decimal(data['cash_balance'])),
            positions_value=Money(Decimal(data['positions_value']))
        )