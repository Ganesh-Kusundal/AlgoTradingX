from dataclasses import dataclass
from datetime import datetime
from src.shared.value_objects.identifiers import SymbolId
from src.shared.value_objects.price import Price
from src.shared.value_objects.quantity import Quantity

@dataclass
class Entity:
    pass

@dataclass
class Bar(Entity):
    symbol_id: SymbolId
    timestamp: datetime     # Bar CLOSE time (critical for backtest)
    open_price: Price
    high_price: Price
    low_price: Price
    close_price: Price
    volume: Quantity