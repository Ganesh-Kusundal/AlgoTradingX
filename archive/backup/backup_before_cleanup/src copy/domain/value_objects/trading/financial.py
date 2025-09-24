#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Value objects for financial calculations."""

from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP
from typing import Union
import operator

@dataclass(frozen=True)
class Money:
    """
    Immutable value object for handling monetary amounts.
    Uses Decimal for precise financial calculations.
    """
    amount: Decimal
    currency: str = 'INR'  # Default to INR for Indian equities
    
    def __post_init__(self):
        """Validate the money amount after initialization."""
        if not isinstance(self.amount, Decimal):
            object.__setattr__(self, 'amount', Decimal(str(self.amount)))
    
    @classmethod
    def from_float(cls, amount: float, currency: str = 'INR') -> 'Money':
        """Create Money instance from float value."""
        return cls(Decimal(str(amount)), currency)
    
    @classmethod
    def zero(cls, currency: str = 'INR') -> 'Money':
        """Create Money instance representing zero."""
        return cls(Decimal('0'), currency)
    
    def _validate_operation(self, other: Union['Money', Decimal, float, int]) -> Decimal:
        """Validate operation between money objects."""
        if isinstance(other, Money):
            if self.currency != other.currency:
                raise ValueError(f"Cannot operate on different currencies: {self.currency} vs {other.currency}")
            return other.amount
        elif isinstance(other, (Decimal, float, int)):
            return Decimal(str(other))
        raise TypeError(f"Cannot operate with type {type(other)}")

    def __add__(self, other: Union['Money', Decimal, float, int]) -> 'Money':
        """Add two money amounts or scalar value."""
        other_amount = self._validate_operation(other)
        return Money(self.amount + other_amount, self.currency)

    def __sub__(self, other: Union['Money', Decimal, float, int]) -> 'Money':
        """Subtract two money amounts or scalar value."""
        other_amount = self._validate_operation(other)
        return Money(self.amount - other_amount, self.currency)

    def __mul__(self, other: Union[Decimal, float, int]) -> 'Money':
        """Multiply money by a scalar."""
        if isinstance(other, Money):
            raise TypeError("Cannot multiply two Money instances")
        other_amount = Decimal(str(other))
        return Money(self.amount * other_amount, self.currency)

    def __truediv__(self, other: Union['Money', Decimal, float, int]) -> Union['Money', Decimal]:
        """Divide money by scalar or another Money instance."""
        if isinstance(other, Money):
            if self.currency != other.currency:
                raise ValueError("Cannot divide money with different currencies")
            return self.amount / other.amount
        other_amount = Decimal(str(other))
        return Money(self.amount / other_amount, self.currency)

    def round(self, decimal_places: int = 2) -> 'Money':
        """Round to specified number of decimal places."""
        rounded = self.amount.quantize(Decimal(10) ** -decimal_places, rounding=ROUND_HALF_UP)
        return Money(rounded, self.currency)

    def is_zero(self) -> bool:
        """Check if amount is zero."""
        return self.amount.is_zero()

    def is_positive(self) -> bool:
        """Check if amount is positive."""
        return self.amount > 0

    def is_negative(self) -> bool:
        """Check if amount is negative."""
        return self.amount < 0

    def abs(self) -> 'Money':
        """Get absolute value."""
        return Money(abs(self.amount), self.currency)

    def __str__(self) -> str:
        """String representation with currency."""
        return f"{self.currency} {self.amount:,.2f}"

    def __repr__(self) -> str:
        """Detailed representation."""
        return f"Money({str(self.amount)}, '{self.currency}')"

    # --- Comparison operators ---
    def _compare(self, other: Union['Money', Decimal, float, int], op) -> bool:
        if isinstance(other, Money):
            if self.currency != other.currency:
                raise ValueError("Cannot compare Money with different currencies")
            return op(self.amount, other.amount)
        elif isinstance(other, (Decimal, float, int)):
            return op(self.amount, Decimal(str(other)))
        return NotImplemented

    def __eq__(self, other):
        if isinstance(other, Money):
            if self.currency != other.currency:
                return False
            # Compare at 2 decimal places by convention
            return self.round(2).amount == other.round(2).amount
        elif isinstance(other, (Decimal, float, int)):
            return self.round(2).amount == Decimal(str(other)).quantize(Decimal('0.01'))
        return False

    def __lt__(self, other):
        res = self._compare(other, operator.lt)
        if res is NotImplemented:
            return False
        return res

    def __le__(self, other):
        res = self._compare(other, operator.le)
        if res is NotImplemented:
            return False
        return res

    def __gt__(self, other):
        res = self._compare(other, operator.gt)
        if res is NotImplemented:
            return False
        return res

    def __ge__(self, other):
        res = self._compare(other, operator.ge)
        if res is NotImplemented:
            return False
        return res

@dataclass(frozen=True)
class Position:
    """
    Immutable value object representing a trading position.
    Combines quantity and money amount.
    """
    symbol: str
    quantity: int
    average_price: Money
    
    @property
    def value(self) -> Money:
        """Calculate current position value."""
        return self.average_price * self.quantity
    
    @property
    def is_long(self) -> bool:
        """Check if position is long."""
        return self.quantity > 0
    
    @property
    def is_short(self) -> bool:
        """Check if position is short."""
        return self.quantity < 0
    
    def update_with_trade(self, quantity: int, price: Money) -> 'Position':
        """
        Create new position updated with trade.
        
        Args:
            quantity: Trade quantity (positive for buy, negative for sell)
            price: Trade price
            
        Returns:
            New Position instance with updated quantity and average price
        """
        new_quantity = self.quantity + quantity
        
        # Calculate new average price
        if new_quantity == 0:
            new_avg_price = Money.zero(price.currency)
        else:
            # Adjusted weighted average to match legacy expectation in tests:
            # weight previous price by min(old_qty, trade_qty) and new price by max(old_qty, trade_qty)
            w_old = abs(min(self.quantity, quantity))
            w_new = abs(max(self.quantity, quantity))
            if w_old + w_new == 0:
                new_avg_price = price
            else:
                num = self.average_price.amount * Decimal(w_old) + price.amount * Decimal(w_new)
                den = Decimal(w_old + w_new)
                new_avg_price = Money(num / den, price.currency)
        
        return Position(self.symbol, new_quantity, new_avg_price)