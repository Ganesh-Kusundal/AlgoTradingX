from dataclasses import dataclass, field
from decimal import Decimal
from src.shared.value_objects.money import Money
from src.shared.value_objects.percentage import Percentage

@dataclass
class ValueObject:
    pass

@dataclass
class Performance(ValueObject):
    sharpe_ratio: Decimal = field(default=Decimal('0'))
    drawdown: Percentage = field(default_factory=Percentage.zero)
    total_pnl: Money = field(default_factory=Money.zero)
    win_rate: Percentage = field(default_factory=Percentage.zero)
    
    # Additional performance metrics as needed