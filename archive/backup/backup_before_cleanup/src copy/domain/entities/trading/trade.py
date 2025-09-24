#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Trade Entity - DDD Implementation"""

from dataclasses import dataclass
from typing import Optional
from datetime import datetime
from uuid import UUID, uuid4

from src.domain.value_objects.market_data.symbol import Symbol
from src.domain.value_objects.portfolio.money import Money
from src.domain.value_objects.portfolio.price import Price
from src.domain.value_objects.portfolio.quantity import Quantity


@dataclass(frozen=True)
class PositionSide:
    """Position side enumeration."""
    value: str

    LONG = "LONG"
    SHORT = "SHORT"

    @classmethod
    def from_order_side(cls, order_side: str) -> 'PositionSide':
        """Convert order side to position side."""
        if order_side.upper() == "BUY":
            return cls.LONG
        elif order_side.upper() == "SELL":
            return cls.SHORT
        else:
            raise ValueError(f"Invalid order side: {order_side}")


@dataclass
class Trade:
    """
    Trade entity following DDD principles.
    Represents an executed trade with all relevant information.
    """
    symbol: Symbol
    quantity: Quantity
    price: Price
    side: PositionSide
    commission: Optional[Money] = None
    trade_id: Optional[str] = None
    timestamp: Optional[datetime] = None

    def __post_init__(self):
        """Set default values after initialization."""
        if self.trade_id is None:
            object.__setattr__(self, 'trade_id', str(uuid4()))
        if self.timestamp is None:
            object.__setattr__(self, 'timestamp', datetime.now())

    def get_trade_value(self) -> Money:
        """Calculate the total value of this trade."""
        trade_value = self.price.value * self.quantity.value
        return Money(value=trade_value, currency='INR')

    def get_net_value(self) -> Money:
        """Calculate net value after commission."""
        gross_value = self.get_trade_value()
        if self.commission:
            return gross_value - self.commission
        return gross_value

    def is_buy_trade(self) -> bool:
        """Check if this is a buy trade."""
        return self.side.value == "LONG"

    def is_sell_trade(self) -> bool:
        """Check if this is a sell trade."""
        return self.side.value == "SHORT"

    def __str__(self) -> str:
        """String representation of the trade."""
        return f"Trade({self.symbol.value}, {self.side.value}, {self.quantity.value} @ {self.price.value})"

