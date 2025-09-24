"""
Simple Portfolio Events - DDD Implementation
Simplified event structure to avoid dataclass inheritance issues
"""

from dataclasses import dataclass, field
from typing import Dict, Any
from decimal import Decimal
from datetime import datetime
from uuid import UUID, uuid4

from src.domain.value_objects import Symbol, Price, Quantity, Money


@dataclass(frozen=True)
class PositionOpened:
    """Event raised when a new position is opened."""
    symbol: Symbol
    quantity: Quantity
    entry_price: Price
    portfolio_id: str
    event_id: UUID = field(default_factory=uuid4)
    occurred_at: datetime = field(default_factory=datetime.utcnow)
    event_type: str = field(default="PositionOpened")
    aggregate_id: str = field(init=False)

    def __post_init__(self):
        object.__setattr__(self, 'aggregate_id', f"portfolio_{self.portfolio_id}")

    def to_dict(self) -> Dict[str, Any]:
        return {
            'event_id': str(self.event_id),
            'occurred_at': self.occurred_at.isoformat(),
            'event_type': self.event_type,
            'aggregate_id': self.aggregate_id,
            'symbol': self.symbol.value,
            'quantity': self.quantity.value,
            'entry_price': str(self.entry_price.value),
            'portfolio_id': self.portfolio_id
        }


@dataclass(frozen=True)
class PositionClosed:
    """Event raised when a position is closed."""
    symbol: Symbol
    quantity: Quantity
    exit_price: Price
    portfolio_id: str
    pnl: Money
    event_id: UUID = field(default_factory=uuid4)
    occurred_at: datetime = field(default_factory=datetime.utcnow)
    event_type: str = field(default="PositionClosed")
    aggregate_id: str = field(init=False)

    def __post_init__(self):
        object.__setattr__(self, 'aggregate_id', f"portfolio_{self.portfolio_id}")

    def to_dict(self) -> Dict[str, Any]:
        return {
            'event_id': str(self.event_id),
            'occurred_at': self.occurred_at.isoformat(),
            'event_type': self.event_type,
            'aggregate_id': self.aggregate_id,
            'symbol': self.symbol.value,
            'quantity': self.quantity.value,
            'exit_price': str(self.exit_price.value),
            'portfolio_id': self.portfolio_id,
            'pnl': str(self.pnl.value)
        }


@dataclass(frozen=True)
class PositionUpdated:
    """Event raised when a position is updated."""
    symbol: Symbol
    new_quantity: Quantity
    new_average_price: Price
    portfolio_id: str
    event_id: UUID = field(default_factory=uuid4)
    occurred_at: datetime = field(default_factory=datetime.utcnow)
    event_type: str = field(default="PositionUpdated")
    aggregate_id: str = field(init=False)

    def __post_init__(self):
        object.__setattr__(self, 'aggregate_id', f"portfolio_{self.portfolio_id}")

    def to_dict(self) -> Dict[str, Any]:
        return {
            'event_id': str(self.event_id),
            'occurred_at': self.occurred_at.isoformat(),
            'event_type': self.event_type,
            'aggregate_id': self.aggregate_id,
            'symbol': self.symbol.value,
            'new_quantity': self.new_quantity.value,
            'new_average_price': str(self.new_average_price.value),
            'portfolio_id': self.portfolio_id
        }


@dataclass(frozen=True)
class PortfolioValueUpdated:
    """Event raised when portfolio value is updated."""
    portfolio_id: str
    total_value: Money
    cash_balance: Money
    positions_value: Money
    event_id: UUID = field(default_factory=uuid4)
    occurred_at: datetime = field(default_factory=datetime.utcnow)
    event_type: str = field(default="PortfolioValueUpdated")
    aggregate_id: str = field(init=False)

    def __post_init__(self):
        object.__setattr__(self, 'aggregate_id', f"portfolio_{self.portfolio_id}")

    def to_dict(self) -> Dict[str, Any]:
        return {
            'event_id': str(self.event_id),
            'occurred_at': self.occurred_at.isoformat(),
            'event_type': self.event_type,
            'aggregate_id': self.aggregate_id,
            'portfolio_id': self.portfolio_id,
            'total_value': str(self.total_value.value),
            'cash_balance': str(self.cash_balance.value),
            'positions_value': str(self.positions_value.value)
        }