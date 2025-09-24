"""
Quantity Value Object - DDD Implementation
Immutable value object following SOLID principles
"""

from pydantic import BaseModel, Field, field_validator
from typing import Union
from decimal import Decimal


class Quantity(BaseModel):
    """
    Quantity value object following DDD principles.
    Immutable and self-validating.
    """
    value: Decimal = Field(..., description="Quantity value")

    @field_validator('value')
    @classmethod
    def validate_quantity(cls, v):
        """Validate quantity constraints."""
        # Convert to Decimal if needed
        if isinstance(v, (int, float, str)):
            v = Decimal(str(v))
        
        if v < 0:
            raise ValueError("Quantity value cannot be negative")
        if v > 1000000:  # Reasonable upper limit
            raise ValueError("Quantity seems unreasonably large")
        return v

    def __str__(self) -> str:
        """String representation."""
        return f"{self.value}"

    def __eq__(self, other) -> bool:
        """Equality comparison."""
        if isinstance(other, Quantity):
            return self.value == other.value
        return False

    def __hash__(self) -> int:
        """Hash for use in sets and dictionaries."""
        return hash(self.value)

    def __repr__(self) -> str:
        """Representation."""
        return f"Quantity(value={self.value})"

    def __add__(self, other: Union['Quantity', int, float, Decimal]) -> 'Quantity':
        """Add quantities."""
        if isinstance(other, Quantity):
            return Quantity(value=self.value + other.value)
        elif isinstance(other, (int, float, Decimal)):
            return Quantity(value=self.value + Decimal(str(other)))
        else:
            raise TypeError(f"Cannot add Quantity with {type(other)}")

    def __sub__(self, other: Union['Quantity', int, float, Decimal]) -> 'Quantity':
        """Subtract quantities."""
        if isinstance(other, Quantity):
            return Quantity(value=self.value - other.value)
        elif isinstance(other, (int, float, Decimal)):
            return Quantity(value=self.value - Decimal(str(other)))
        else:
            raise TypeError(f"Cannot subtract Quantity with {type(other)}")

    def __mul__(self, other: Union[int, float, Decimal]) -> 'Quantity':
        """Multiply quantity by scalar."""
        if isinstance(other, (int, float, Decimal)):
            return Quantity(value=self.value * Decimal(str(other)))
        else:
            raise TypeError(f"Cannot multiply Quantity with {type(other)}")

    def __truediv__(self, other: Union[int, float, Decimal]) -> 'Quantity':
        """Divide quantity by scalar."""
        if isinstance(other, (int, float, Decimal)):
            other_decimal = Decimal(str(other))
            if other_decimal == 0:
                raise ValueError("Cannot divide by zero")
            return Quantity(value=self.value / other_decimal)
        else:
            raise TypeError(f"Cannot divide Quantity by {type(other)}")

    def __lt__(self, other: 'Quantity') -> bool:
        """Less than comparison."""
        if isinstance(other, Quantity):
            return self.value < other.value
        return NotImplemented

    def __le__(self, other: 'Quantity') -> bool:
        """Less than or equal comparison."""
        if isinstance(other, Quantity):
            return self.value <= other.value
        return NotImplemented

    def __gt__(self, other: 'Quantity') -> bool:
        """Greater than comparison."""
        if isinstance(other, Quantity):
            return self.value > other.value
        return NotImplemented

    def __ge__(self, other: 'Quantity') -> bool:
        """Greater than or equal comparison."""
        if isinstance(other, Quantity):
            return self.value >= other.value
        return NotImplemented

    def is_zero(self) -> bool:
        """Check if quantity is zero."""
        return self.value == Decimal('0')

    def is_positive(self) -> bool:
        """Check if quantity is positive."""
        return self.value > Decimal('0')