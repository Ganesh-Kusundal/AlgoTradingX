"""
Order Entity - DDD Implementation
Clean domain model following SOLID principles
"""

from dataclasses import dataclass, field
from typing import Optional
from enum import Enum
from uuid import UUID, uuid4
from datetime import datetime

from src.domain.value_objects import Symbol, Price, Quantity


class OrderType(Enum):
    """Order type enumeration."""
    MARKET = 'MARKET'
    LIMIT = 'LIMIT'
    STOP = 'STOP'
    STOP_LIMIT = 'STOP_LIMIT'


class OrderSide(Enum):
    """Order side enumeration."""
    BUY = 'BUY'
    SELL = 'SELL'


class OrderStatus(Enum):
    """Order status enumeration."""
    PENDING = 'PENDING'
    PARTIALLY_FILLED = 'PARTIALLY_FILLED'
    FILLED = 'FILLED'
    CANCELLED = 'CANCELLED'
    REJECTED = 'REJECTED'


@dataclass
class Order:
    """
    Order entity following DDD principles.
    Encapsulates order business logic and state.
    """
    symbol: Symbol
    order_type: OrderType
    side: OrderSide
    quantity: Quantity
    price: Optional[Price] = None
    stop_price: Optional[Price] = None
    status: OrderStatus = OrderStatus.PENDING
    filled_quantity: Quantity = field(default_factory=lambda: Quantity(value=0))
    id: UUID = field(default_factory=uuid4)
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    last_fill_price: Optional[Price] = field(default=None)
    filled_price: Optional[Price] = field(default=None)
    last_fill_time: Optional[datetime] = field(default=None)
    cancelled_at: Optional[datetime] = field(default=None)

    def fill(self, fill_quantity: Quantity, fill_price: Price) -> None:
        """
        Fill the order with specified quantity and price.
        Business logic encapsulated in the entity.
        """
        if self.status not in [OrderStatus.PENDING, OrderStatus.PARTIALLY_FILLED]:
            if self.status == OrderStatus.CANCELLED:
                raise ValueError("Cannot fill cancelled order")
            elif self.status == OrderStatus.FILLED:
                raise ValueError("Cannot fill already filled order")
            else:
                raise ValueError(f"Cannot fill order with status {self.status}")

        if fill_quantity.value > (self.quantity.value - self.filled_quantity.value):
            raise ValueError("Fill quantity exceeds remaining quantity")

        # Update filled quantity
        self.filled_quantity = Quantity(value=self.filled_quantity.value + fill_quantity.value)
        
        # Update fill details
        self.last_fill_price = fill_price
        self.filled_price = fill_price  # For test compatibility
        self.last_fill_time = datetime.utcnow()

        # Update status
        if self.filled_quantity.value == self.quantity.value:
            self.status = OrderStatus.FILLED
        else:
            self.status = OrderStatus.PARTIALLY_FILLED

        self.updated_at = datetime.utcnow()

    def cancel(self) -> None:
        """
        Cancel the order.
        Business logic encapsulated in the entity.
        """
        if self.status not in [OrderStatus.PENDING, OrderStatus.PARTIALLY_FILLED]:
            if self.status == OrderStatus.FILLED:
                raise ValueError("Cannot cancel filled order")
            else:
                raise ValueError(f"Cannot cancel order with status {self.status}")

        self.status = OrderStatus.CANCELLED
        self.cancelled_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()

    def reject(self, reason: str) -> None:
        """
        Reject the order.
        Business logic encapsulated in the entity.
        """
        if self.status != OrderStatus.PENDING:
            raise ValueError(f"Cannot reject order with status {self.status}")

        self.status = OrderStatus.REJECTED
        self.updated_at = datetime.utcnow()

    @property
    def remaining_quantity(self) -> Quantity:
        """Calculate remaining quantity to be filled."""
        return Quantity(self.quantity.value - self.filled_quantity.value)

    @property
    def is_completely_filled(self) -> bool:
        """Check if order is completely filled."""
        return self.status == OrderStatus.FILLED

    @property
    def is_active(self) -> bool:
        """Check if order is active (pending or partially filled)."""
        return self.status in [OrderStatus.PENDING, OrderStatus.PARTIALLY_FILLED]

    def can_be_filled(self) -> bool:
        """Check if order can be filled."""
        return self.is_active and self.remaining_quantity.value > 0

    def validate(self) -> list[str]:
        """
        Validate order business rules.
        Returns list of validation errors.
        """
        errors = []

        if self.quantity.value <= 0:
            errors.append("Quantity must be positive")

        if self.order_type == OrderType.LIMIT and not self.price:
            errors.append("Limit orders must have a price")

        if self.order_type in [OrderType.STOP, OrderType.STOP_LIMIT] and not self.stop_price:
            errors.append("Stop orders must have a stop price")

        if self.price and self.price.value <= 0:
            errors.append("Price must be positive")

        if self.stop_price and self.stop_price.value <= 0:
            errors.append("Stop price must be positive")

        return errors

    def get_remaining_quantity(self) -> Quantity:
        """Get remaining quantity to be filled."""
        return Quantity(value=self.quantity.value - self.filled_quantity.value)
    
    def remaining_quantity(self) -> Quantity:
        """Get remaining quantity to be filled (alias for test compatibility)."""
        return self.get_remaining_quantity()

    def get_value(self) -> Price:
        """Get total order value."""
        return Price(value=self.price.value * self.quantity.value)
    
    def order_value(self) -> Price:
        """Get total order value (alias for test compatibility)."""
        return self.get_value()

    def get_filled_value(self) -> Price:
        """Get filled value."""
        if self.last_fill_price:
            return Price(value=self.last_fill_price.value * self.filled_quantity.value)
        return Price(value=0)
    
    def filled_value(self) -> Price:
        """Get filled value (alias for test compatibility)."""
        return self.get_filled_value()

    def is_buy(self) -> bool:
        """Check if this is a buy order."""
        return self.side == OrderSide.BUY

    def is_sell(self) -> bool:
        """Check if this is a sell order."""
        return self.side == OrderSide.SELL

    @classmethod 
    def create_market_order(
        cls, 
        symbol: 'Symbol', 
        side: OrderSide, 
        quantity: 'Quantity'
    ) -> 'Order':
        """Factory method to create a market order."""
        return cls(
            symbol=symbol,
            side=side,
            order_type=OrderType.MARKET,
            quantity=quantity,
            price=None  # Market orders don't have a price
        )