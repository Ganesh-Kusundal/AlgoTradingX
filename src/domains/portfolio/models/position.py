from dataclasses import dataclass, field
from src.shared.value_objects.identifiers import SymbolId
from src.shared.value_objects.quantity import Quantity
from src.shared.value_objects.price import Price
from src.shared.value_objects.money import Money

@dataclass
class Entity:
    pass

@dataclass
class RealizationPolicy:
    pass

@dataclass
class FIFOPolicy(RealizationPolicy):
    pass

@dataclass
class Position(Entity):
    symbol_id: SymbolId
    quantity: Quantity
    average_price: Price
    realized_pnl: Money = field(default_factory=Money.zero)
    realization_policy: RealizationPolicy = field(default_factory=FIFOPolicy)

    def increase_position(self, qty: Quantity, price: Price) -> None:
        if self.quantity.value == 0:
            self.quantity = qty
            self.average_price = price
        else:
            total_cost = (
                self.quantity.value * self.average_price.value
                + qty.value * price.value
            )
            self.quantity = Quantity(value=self.quantity.value + qty.value)
            self.average_price = Price(value=total_cost / self.quantity.value)

    def reduce_position(self, qty: Quantity, price: Price) -> Money:
        assert qty.value <= self.quantity.value, "Cannot sell more than held"

        pnl_per_unit = price.value - self.average_price.value
        realized_pnl = Money(amount=qty.value * pnl_per_unit)

        self.quantity = Quantity(value=self.quantity.value - qty.value)
        self.realized_pnl += realized_pnl

        return realized_pnl

    def market_value(self, current_price: Price) -> Money:
        return Money(amount=self.quantity.value * current_price.value)

    def is_empty(self) -> bool:
        return self.quantity.value == 0

    @classmethod
    def empty(cls, symbol_id: SymbolId):
        return cls(
            symbol_id=symbol_id,
            quantity=Quantity(value=0),
            average_price=Price(value=0),
        )