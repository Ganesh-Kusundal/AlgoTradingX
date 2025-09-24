from dataclasses import dataclass
from datetime import datetime
from src.shared.value_objects.identifiers import FillId, OrderId
from src.shared.value_objects.quantity import Quantity
from src.shared.value_objects.price import Price

@dataclass
class Entity:
    pass

@dataclass
class Fill(Entity):
    fill_id: FillId
    order_id: OrderId
    quantity: Quantity
    price: Price
    timestamp: datetime
    execution_id: str