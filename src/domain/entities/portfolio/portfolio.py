"""
Portfolio Entity - DDD Implementation
Clean domain model following SOLID principles
"""

from dataclasses import dataclass, field
from typing import Dict, Optional, Union
from uuid import UUID, uuid4
from datetime import datetime
from decimal import Decimal

from src.domain.value_objects import Symbol, Money
from src.domain.entities.portfolio.position import Position
from src.domain.value_objects.portfolio.quantity import Quantity
from src.domain.value_objects.portfolio.price import Price


@dataclass
class Portfolio:
    """
    Portfolio entity following DDD principles.
    Encapsulates portfolio business logic and state.
    """
    name: str
    cash_balance: Money
    positions: Dict[str, Position] = field(default_factory=dict)
    id: UUID = field(default_factory=uuid4)
    created_at: datetime = field(default_factory=datetime.utcnow)
    last_updated: Optional[datetime] = None

    def add_position(self, position: Union[Position, Dict]) -> None:
        """
        Add or update a position in the portfolio.
        Business logic encapsulated in the entity.
        Accepts either a Position object or a dictionary with position data.
        """
        # Convert dictionary to Position object if needed
        if isinstance(position, dict):
            symbol = position['symbol']
            quantity = Quantity(value=position['quantity']) if not isinstance(position['quantity'], Quantity) else position['quantity']
            average_price = Price(value=position['average_price']) if not isinstance(position['average_price'], Price) else position['average_price']
            position = Position(symbol=symbol, quantity=quantity, average_price=average_price)
        
        symbol_key = position.symbol.value
        existing_position = self.positions.get(symbol_key)

        if existing_position:
            # Update existing position
            new_quantity = existing_position.quantity.value + position.quantity.value
            new_total_cost = (existing_position.average_price.value * existing_position.quantity.value +
                            position.average_price.value * position.quantity.value)
            new_average_price = new_total_cost / new_quantity

            existing_position.quantity = existing_position.quantity.__class__(value=new_quantity)
            existing_position.average_price = existing_position.average_price.__class__(value=new_average_price)
        else:
            # Add new position
            self.positions[symbol_key] = position

        self.last_updated = datetime.utcnow()

    def remove_position(self, symbol: Symbol) -> Optional[Position]:
        """
        Remove a position from the portfolio.
        Business logic encapsulated in the entity.
        """
        symbol_key = symbol.value
        position = self.positions.pop(symbol_key, None)
        
        if position:
            self.last_updated = datetime.utcnow()
        
        return position

    def get_position(self, symbol: Symbol) -> Optional[Position]:
        """Get a position by symbol."""
        return self.positions.get(symbol.value)

    def has_position(self, symbol: Symbol) -> bool:
        """Check if portfolio has a position for the symbol."""
        return symbol.value in self.positions

    def get_total_positions_count(self) -> int:
        """Get total number of positions."""
        return len(self.positions)

    def get_symbols(self) -> list[Symbol]:
        """Get all symbols in the portfolio."""
        return [Symbol(symbol_key) for symbol_key in self.positions.keys()]

    def update_cash_balance(self, new_amount: Money) -> None:
        """
        Update cash balance to new amount.
        Business logic encapsulated in the entity.
        """
        if new_amount.value < 0:
            raise ValueError("Cash balance cannot be negative")
        
        self.cash_balance = new_amount
        self.last_updated = datetime.utcnow()

    def can_afford(self, amount: Money) -> bool:
        """Check if portfolio can afford the amount."""
        return self.cash_balance.value >= amount.value

    def validate(self) -> list[str]:
        """
        Validate portfolio business rules.
        Returns list of validation errors.
        """
        errors = []

        if not self.name or not self.name.strip():
            errors.append("Portfolio name cannot be empty")

        if self.cash_balance.value < 0:
            errors.append("Cash balance cannot be negative")

        # Validate positions
        for symbol_key, position in self.positions.items():
            position_errors = position.validate()
            for error in position_errors:
                errors.append(f"Position {symbol_key}: {error}")

        return errors

    def get_summary(self) -> Dict[str, any]:
        """
        Get portfolio summary.
        Business logic encapsulated in the entity.
        """
        return {
            'id': str(self.id),
            'name': self.name,
            'cash_balance': float(self.cash_balance.value),
            'positions_count': self.get_total_positions_count(),
            'symbols': [symbol.value for symbol in self.get_symbols()],
            'created_at': self.created_at.isoformat(),
            'last_updated': self.last_updated.isoformat() if self.last_updated else None
        }