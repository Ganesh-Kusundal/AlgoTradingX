from dataclasses import dataclass
from datetime import datetime
from src.shared.value_objects.identifiers import SymbolId
from src.shared.value_objects.price import Price
from src.shared.value_objects.quantity import Quantity
from src.domains.trading.models.order import OrderSide

@dataclass
class Entity:
    pass

@dataclass
class Tick(Entity):
    symbol_id: SymbolId
    timestamp: datetime
    price: Price
    quantity: Quantity
    side: OrderSide