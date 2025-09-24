from dataclasses import dataclass, field
from typing import Optional, Set
from enum import Enum
from src.shared.value_objects.identifiers import OrderId, SymbolId
from src.shared.value_objects.quantity import Quantity
from src.shared.value_objects.price import Price
from src.domains.trading.models.fill import Fill

class OrderState(Enum):
    NEW = "NEW"
    ACKNOWLEDGED = "ACK"
    PARTIALLY_FILLED = "PARTIAL"
    FILLED = "FILLED"
    CANCELLED = "CANCELLED"
    REJECTED = "REJECTED"

class OrderType(Enum):
    MARKET = "MARKET"
    LIMIT = "LIMIT"
    STOPLOSS = "STOPLOSS"

class OrderSide(Enum):
    BUY = "BUY"
    SELL = "SELL"

@dataclass
class AggregateRoot:
    pass

@dataclass
class Order(AggregateRoot):
    order_id: OrderId
    symbol_id: SymbolId
    side: OrderSide
    quantity: Quantity
    price: Optional[Price]
    order_type: OrderType
    state: OrderState = OrderState.NEW
    filled_quantity: Quantity = field(default_factory=Quantity.zero)
    average_fill_price: Optional[Price] = None
    risk_approvals: Set[str] = field(default_factory=set)

    def apply_fill(self, fill: Fill) -> None:
        """Apply fill with state machine enforcement"""
        assert self.state in {OrderState.ACKNOWLEDGED, OrderState.PARTIALLY_FILLED}
        assert self.filled_quantity.value + fill.quantity.value <= self.quantity.value

        self.filled_quantity = Quantity(value=self.filled_quantity.value + fill.quantity.value)
        self.state = (
            OrderState.FILLED
            if self.filled_quantity.value == self.quantity.value
            else OrderState.PARTIALLY_FILLED
        )

        if self.average_fill_price is None:
            self.average_fill_price = fill.price
        else:
            total_value = (
                self.average_fill_price.value * (self.filled_quantity.value - fill.quantity.value)
                + fill.price.value * fill.quantity.value
            )
            self.average_fill_price = Price(value=total_value / self.filled_quantity.value)

    def can_cancel(self) -> bool:
        """Orders can only be cancelled in certain states"""
        return self.state in {OrderState.NEW, OrderState.ACKNOWLEDGED, OrderState.PARTIALLY_FILLED}

    def requires_risk_approval(self) -> bool:
        """All orders require risk approval before submission"""
        return len(self.risk_approvals) == 0