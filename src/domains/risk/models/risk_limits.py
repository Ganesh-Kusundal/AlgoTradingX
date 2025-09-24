
from dataclasses import dataclass, field
from .....shared.value_objects.money import Money

@dataclass
class GlobalRiskLimit:
    max_daily_loss: Money = field(default_factory=lambda: Money(amount=10000))
    max_orders_per_minute: int = 10
