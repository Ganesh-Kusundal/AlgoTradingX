"""
Price Value Object - DDD Implementation
Immutable value object following SOLID principles
"""

from pydantic import BaseModel, Field, field_validator
from decimal import Decimal
from typing import Union


class Price(BaseModel):
    """
    Price value object following DDD principles.
    Immutable and self-validating.
    """
    value: Decimal = Field(..., description="Price value")

    @field_validator('value')
    @classmethod
    def validate_price(cls, v):
        """Validate price constraints."""
        # Convert to Decimal if needed
        if isinstance(v, (int, float, str)):
            v = Decimal(str(v))
        
        if v < 0:
            raise ValueError("Price value cannot be negative")
        if v > Decimal('999999.99'):
            raise ValueError("Price seems unreasonably high")
        return v

    def __str__(self) -> str:
        """String representation."""
        return f"${self.value}"

    def __eq__(self, other) -> bool:
        """Equality comparison."""
        if isinstance(other, Price):
            return self.value == other.value
        return False

    def __hash__(self) -> int:
        """Hash for use in sets and dictionaries."""
        return hash(self.value)

    def __repr__(self) -> str:
        """Representation."""
        return f"Price(value={self.value})"

    def __add__(self, other: Union['Price', Decimal, float, int]) -> 'Price':
        """Add prices."""
        if isinstance(other, Price):
            return Price(value=self.value + other.value)
        elif isinstance(other, (Decimal, float, int)):
            return Price(value=self.value + Decimal(str(other)))
        else:
            raise TypeError(f"Cannot add Price with {type(other)}")

    def __sub__(self, other: Union['Price', Decimal, float, int]) -> 'Price':
        """Subtract prices."""
        if isinstance(other, Price):
            return Price(value=self.value - other.value)
        elif isinstance(other, (Decimal, float, int)):
            return Price(value=self.value - Decimal(str(other)))
        else:
            raise TypeError(f"Cannot subtract Price with {type(other)}")

    def __mul__(self, other: Union[Decimal, float, int]) -> 'Price':
        """Multiply price by scalar."""
        if isinstance(other, (Decimal, float, int)):
            return Price(value=self.value * Decimal(str(other)))
        else:
            raise TypeError(f"Cannot multiply Price with {type(other)}")

    def __truediv__(self, other: Union[Decimal, float, int]) -> 'Price':
        """Divide price by scalar."""
        if isinstance(other, (Decimal, float, int)):
            divisor = Decimal(str(other))
            if divisor == 0:
                raise ValueError("Cannot divide by zero")
            return Price(value=self.value / divisor)
        else:
            raise TypeError(f"Cannot divide Price by {type(other)}")

    def __lt__(self, other: 'Price') -> bool:
        """Less than comparison."""
        if isinstance(other, Price):
            return self.value < other.value
        return NotImplemented

    def __le__(self, other: 'Price') -> bool:
        """Less than or equal comparison."""
        if isinstance(other, Price):
            return self.value <= other.value
        return NotImplemented

    def __gt__(self, other: 'Price') -> bool:
        """Greater than comparison."""
        if isinstance(other, Price):
            return self.value > other.value
        return NotImplemented

    def __ge__(self, other: 'Price') -> bool:
        """Greater than or equal comparison."""
        if isinstance(other, Price):
            return self.value >= other.value
        return NotImplemented