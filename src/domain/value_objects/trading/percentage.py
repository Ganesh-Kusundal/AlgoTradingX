#!/usr/bin/env python3
"""
Percentage Value Object - DDD Implementation
Immutable value object for percentage values
"""

from pydantic import BaseModel, Field, field_validator
from decimal import Decimal
from typing import Union


class Percentage(BaseModel):
    """
    Percentage value object following DDD principles.
    Immutable and self-validating.
    """
    value: Decimal = Field(..., description="Percentage value (0.01 = 1%)")

    @field_validator('value')
    @classmethod
    def validate_percentage(cls, v):
        """Validate percentage constraints."""
        if v < Decimal('-100'):
            raise ValueError("Percentage cannot be less than -100%")
        if v > Decimal('1000'):  # Allow up to 1000% for extreme cases
            raise ValueError("Percentage seems unreasonably large")
        return v

    def __str__(self) -> str:
        """String representation."""
        return f"{self.value * 100:.2f}%"

    def __add__(self, other: 'Percentage') -> 'Percentage':
        """Add percentages."""
        return Percentage(value=self.value + other.value)

    def __sub__(self, other: 'Percentage') -> 'Percentage':
        """Subtract percentages."""
        return Percentage(value=self.value - other.value)

    def __mul__(self, other: Union[Decimal, int, float]) -> 'Percentage':
        """Multiply percentage."""
        return Percentage(value=self.value * Decimal(str(other)))

    def __truediv__(self, other: Union[Decimal, int, float]) -> 'Percentage':
        """Divide percentage."""
        return Percentage(value=self.value / Decimal(str(other)))

    def __eq__(self, other: 'Percentage') -> bool:
        """Check equality."""
        return self.value == other.value

    def __lt__(self, other: 'Percentage') -> bool:
        """Less than comparison."""
        return self.value < other.value

    def __le__(self, other: 'Percentage') -> bool:
        """Less than or equal comparison."""
        return self.value <= other.value

    def __gt__(self, other: 'Percentage') -> bool:
        """Greater than comparison."""
        return self.value > other.value

    def __ge__(self, other: 'Percentage') -> bool:
        """Greater than or equal comparison."""
        return self.value >= other.value

    def to_decimal(self) -> Decimal:
        """Convert to decimal (0.01 for 1%)."""
        return self.value

    def to_float(self) -> float:
        """Convert to float."""
        return float(self.value)

    @classmethod
    def from_percent(cls, percent: Union[Decimal, int, float]) -> 'Percentage':
        """Create percentage from percent value (e.g., 5.0 for 5%)."""
        return cls(value=Decimal(str(percent)) / 100)

    @classmethod
    def from_decimal(cls, decimal: Union[Decimal, int, float]) -> 'Percentage':
        """Create percentage from decimal value (e.g., 0.05 for 5%)."""
        return cls(value=Decimal(str(decimal)))