from dataclasses import dataclass, field
from typing import Dict
from src.shared.value_objects.identifiers import PortfolioId, AccountId, SymbolId
from src.shared.value_objects.money import Money
from src.domains.portfolio.models.position import Position
from src.domains.trading.models.order import OrderSide
from src.domains.trading.models.fill import Fill

@dataclass
class AggregateRoot:
    pass

@dataclass
class Portfolio(AggregateRoot):
    portfolio_id: PortfolioId
    account_id: AccountId
    positions: Dict[SymbolId, Position] = field(default_factory=dict)
    cash_balance: Money = field(default_factory=lambda: Money(amount=100000))
    margin_used: Money = field(default_factory=Money.zero)

    def apply_fill(self, fill: Fill, side: OrderSide) -> None:
        symbol_id = fill.order_id.symbol_id

        if symbol_id not in self.positions:
            self.positions[symbol_id] = Position.empty(symbol_id)

        position = self.positions[symbol_id]

        if side == OrderSide.BUY:
            position.increase_position(fill.quantity, fill.price)
            self.cash_balance -= Money(amount=fill.quantity.value * fill.price.value)
        else:  # SELL
            realized_pnl = position.reduce_position(fill.quantity, fill.price)
            self.cash_balance += Money(amount=fill.quantity.value * fill.price.value)

        if position.is_empty():
            del self.positions[symbol_id]

    def total_exposure(self) -> Money:
        return sum((pos.market_value() for pos in self.positions.values()), Money.zero())

    def validate_exposure_limit(self, limit: Money) -> bool:
        return self.total_exposure() <= limit