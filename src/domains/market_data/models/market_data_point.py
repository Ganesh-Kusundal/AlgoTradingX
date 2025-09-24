from dataclasses import dataclass
from datetime import datetime
from src.shared.value_objects.identifiers import SymbolId
from src.shared.value_objects.price import Price
from src.shared.value_objects.quantity import Quantity

@dataclass
class Entity:
    pass

@dataclass
class MarketDataPoint(Entity):
    symbol_id: SymbolId
    timestamp: datetime
    price: Price
    quantity: Quantity
    # Additional fields as needed for market data points