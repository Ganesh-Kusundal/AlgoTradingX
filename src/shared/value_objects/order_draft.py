
from dataclasses import dataclass
from typing import Optional
from .identifiers import SymbolId, StrategyId, SignalId
from .quantity import Quantity
from .price import Price
from ...domain.entities.trading.order import OrderType, OrderSide

@dataclass(frozen=True)
class OrderDraft:
    """
    Order Draft value object for risk evaluation.
    """
    symbol_id: SymbolId
    side: OrderSide
    quantity: Quantity
    price: Optional[Price]
    order_type: OrderType
    strategy_id: StrategyId
    signal_id: SignalId
