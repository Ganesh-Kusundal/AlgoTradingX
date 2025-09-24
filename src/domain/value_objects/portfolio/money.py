"""
Money Value Object - DDD Implementation
Immutable value object following SOLID principles
"""

from pydantic import BaseModel, Field, field_validator
from decimal import Decimal
from typing import Union


class Money(BaseModel):
    """
    Money value object following DDD principles.
    Immutable and self-validating.
    """
    value: Decimal = Field(..., description="Money value")

    @field_validator('value')
    @classmethod
    def validate_money(cls, v):
        """Validate money constraints."""
        if v < 0:
            raise ValueError("Money value cannot be negative")
        if v > Decimal('999999999.99'):
            raise ValueError("Money value seems unreasonably large")
        return v

    def __str__(self) -> str:
        """String representation."""
        return f"${self.value}"

    def __eq__(self, other) -> bool:
        """Equality comparison."""
        if isinstance(other, Money):
            return self.value == other.value
        return False

    def __hash__(self) -> int:
        """Hash for use in sets and dictionaries."""
        return hash(self.value)

    def __repr__(self) -> str:
        """Representation."""
        return f"Money(value={self.value})"

    def __add__(self, other: Union['Money', Decimal, float, int]) -> 'Money':
        """Add money amounts."""
        if isinstance(other, Money):
            return Money(value=self.value + other.value)
        elif isinstance(other, (Decimal, float, int)):
            return Money(value=self.value + Decimal(str(other)))
        else:
            raise TypeError(f"Cannot add Money with {type(other)}")

    def __sub__(self, other: Union['Money', Decimal, float, int]) -> 'Money':
        """Subtract money amounts."""
        if isinstance(other, Money):
            return Money(value=self.value - other.value)
        elif isinstance(other, (Decimal, float, int)):
            return Money(value=self.value - Decimal(str(other)))
        else:
            raise TypeError(f"Cannot subtract Money with {type(other)}")

    def __mul__(self, other: Union[Decimal, float, int]) -> 'Money':
        """Multiply money by scalar."""
        if isinstance(other, (Decimal, float, int)):
            return Money(value=self.value * Decimal(str(other)))
        else:
            raise TypeError(f"Cannot multiply Money with {type(other)}")

    def __truediv__(self, other: Union[Decimal, float, int]) -> 'Money':
        """Divide money by scalar."""
        if isinstance(other, (Decimal, float, int)):
            divisor = Decimal(str(other))
            if divisor == 0:
                raise ValueError("Cannot divide by zero")
            return Money(value=self.value / divisor)
        else:
            raise TypeError(f"Cannot divide Money by {type(other)}")

    def __lt__(self, other: Union['Money', Decimal, float, int]) -> bool:
        """Less than comparison."""
        if isinstance(other, Money):
            return self.value < other.value
        elif isinstance(other, (Decimal, float, int)):
            return self.value < Decimal(str(other))
        else:
            raise TypeError(f"Cannot compare Money with {type(other)}")

    def __le__(self, other: Union['Money', Decimal, float, int]) -> bool:
        """Less than or equal comparison."""
        if isinstance(other, Money):
            return self.value <= other.value
        elif isinstance(other, (Decimal, float, int)):
            return self.value <= Decimal(str(other))
        else:
            raise TypeError(f"Cannot compare Money with {type(other)}")

    def __gt__(self, other: Union['Money', Decimal, float, int]) -> bool:
        """Greater than comparison."""
        if isinstance(other, Money):
            return self.value > other.value
        elif isinstance(other, (Decimal, float, int)):
            return self.value > Decimal(str(other))
        else:
            raise TypeError(f"Cannot compare Money with {type(other)}")

    def __ge__(self, other: Union['Money', Decimal, float, int]) -> bool:
        """Greater than or equal comparison."""
        if isinstance(other, Money):
            return self.value >= other.value
        elif isinstance(other, (Decimal, float, int)):
            return self.value >= Decimal(str(other))
        else:
            raise TypeError(f"Cannot compare Money with {type(other)}")

    @classmethod
    def zero(cls) -> 'Money':
        """Create zero money value."""
        return cls(value=Decimal('0'))