
"""
Position Entity - DDD Implementation
Clean domain model following SOLID principles
"""

from dataclasses import dataclass, field
from typing import Optional, Dict
from uuid import UUID, uuid4
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP

from src.domain.value_objects import Symbol, Price, Quantity, Money, Percentage


@dataclass
class Position:
    """
    Position entity following DDD principles.
    Encapsulates position business logic and state.
    """
    symbol: Symbol
    quantity: Quantity
    average_price: Price
    id: UUID = field(default_factory=uuid4)
    created_at: datetime = field(default_factory=datetime.utcnow)
    last_updated: datetime = field(default_factory=datetime.utcnow)

    def add_to_position(self, additional_quantity: Quantity, additional_price: Price) -> None:
        """
        Add to existing position.
        Business logic encapsulated in the entity.
        """
        if additional_quantity.value <= Decimal('0'):
            raise ValueError("Additional quantity must be positive")

        if additional_price.value <= Decimal('0'):
            raise ValueError("Additional price must be positive")

        # Calculate new average price using Decimal arithmetic
        total_cost = (self.average_price.value * self.quantity.value +
                     additional_price.value * additional_quantity.value)
        total_quantity = self.quantity.value + additional_quantity.value
        new_average_price = (total_cost / total_quantity).quantize(Decimal('0.00000000000001'), rounding=ROUND_HALF_UP)

        # Update position
        self.quantity = Quantity(value=total_quantity)
        self.average_price = Price(value=new_average_price)
        self.last_updated = datetime.utcnow()

    def remove_from_position(self, reduction_quantity: Quantity) -> None:
        """
        Remove from existing position (alias for reduce_position for test compatibility).
        Business logic encapsulated in the entity.
        """
        self.reduce_position(reduction_quantity)

    def reduce_position(self, reduction_quantity: Quantity) -> None:
        """
        Reduce position size.
        Business logic encapsulated in the entity.
        """
        if reduction_quantity.value <= Decimal('0'):
            raise ValueError("Reduction quantity must be positive")

        if reduction_quantity.value > self.quantity.value:
            raise ValueError("Cannot remove more quantity than available")

        self.quantity = Quantity(value=self.quantity.value - reduction_quantity.value)
        self.last_updated = datetime.utcnow()

    def close_position(self) -> None:
        """
        Close the position completely.
        Business logic encapsulated in the entity.
        """
        self.quantity = Quantity(value=Decimal('0'))
        self.last_updated = datetime.utcnow()

    def get_unrealized_pnl(self, current_price: Price) -> Money:
        """Get unrealized P&L."""
        return Money(value=self.calculate_unrealized_pnl(current_price))

    def calculate_unrealized_pnl(self, current_price: Price) -> Decimal:
        """
        Calculate unrealized P&L.
        Business logic encapsulated in the entity.
        """
        if self.quantity.value == Decimal('0'):
            return Decimal('0')

        cost_basis = self.average_price.value * self.quantity.value
        current_value = current_price.value * self.quantity.value
        return current_value - cost_basis

    def get_percentage_change(self, current_price: Price) -> Percentage:
        """Get percentage change."""
        return Percentage(value=self.calculate_unrealized_pnl_percentage(current_price) / Decimal('100'))

    def calculate_unrealized_pnl_percentage(self, current_price: Price) -> Decimal:
        """
        Calculate unrealized P&L percentage.
        Business logic encapsulated in the entity.
        """
        if self.quantity.value == Decimal('0'):
            return Decimal('0')

        unrealized_pnl = self.calculate_unrealized_pnl(current_price)
        cost_basis = self.average_price.value * self.quantity.value
        return (unrealized_pnl / cost_basis) * Decimal('100') if cost_basis > Decimal('0') else Decimal('0')

    def is_profitable(self, current_price: Price) -> bool:
        """Check if position is profitable at current price."""
        return self.calculate_unrealized_pnl(current_price) > Decimal('0')

    def is_losing(self, current_price: Price) -> bool:
        """Check if position is losing at current price."""
        return self.calculate_unrealized_pnl(current_price) < Decimal('0')

    def is_flat(self, current_price: Price) -> bool:
        """Check if position is flat at current price."""
        return abs(self.calculate_unrealized_pnl(current_price)) < Decimal('0.01')  # Small tolerance

    def is_empty(self) -> bool:
        """Check if position is empty."""
        return self.quantity.value == Decimal('0')

    @property
    def total_value_at_average(self) -> Decimal:
        """Get total value at average price."""
        return self.average_price.value * self.quantity.value

    def get_value(self) -> Price:
        """Get position value as Price object for test compatibility."""
        return Price(value=self.total_value_at_average)

    def validate(self) -> list[str]:
        """
        Validate position business rules.
        Returns list of validation errors.
        """
        errors = []

        if self.quantity.value < Decimal('0'):
            errors.append("Quantity cannot be negative")

        if self.average_price.value <= Decimal('0'):
            errors.append("Average price must be positive")

        return errors

    def get_summary(self, current_price: Optional[Price] = None) -> Dict[str, Decimal]:
        """
        Get position summary.
        Business logic encapsulated in the entity.
        """
        summary = {
            'id': str(self.id),
            'symbol': self.symbol.value,
            'quantity': self.quantity.value,
            'average_price': self.average_price.value,
            'total_value_at_average': self.total_value_at_average,
            'created_at': self.created_at.isoformat(),
            'last_updated': self.last_updated.isoformat()
        }

        if current_price:
            summary.update({
                'current_price': current_price.value,
                'unrealized_pnl': self.calculate_unrealized_pnl(current_price),
                'unrealized_pnl_percentage': self.calculate_unrealized_pnl_percentage(current_price),
                'is_profitable': self.is_profitable(current_price),
                'is_losing': self.is_losing(current_price),
                'is_flat': self.is_flat(current_price)
            })

        return summary
