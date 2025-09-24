from dataclasses import dataclass, field
from decimal import Decimal
from src.shared.value_objects.money import Money
from src.shared.value_objects.percentage import Percentage

@dataclass
class ValueObject:
    pass

@dataclass
class MarginCalculation(ValueObject):
    initial_margin_rate: Percentage = field(default_factory=Percentage.zero)
    maintenance_margin_rate: Percentage = field(default_factory=Percentage.zero)
    margin_borrowing_rate: Percentage = field(default_factory=Percentage.zero)
    
    def calculate_initial_margin(self, position_value: Money) -> Money:
        """Calculate initial margin requirement"""
        return Money(amount=position_value.amount * self.initial_margin_rate.value)
        
    def calculate_maintenance_margin(self, position_value: Money) -> Money:
        """Calculate maintenance margin requirement"""
        return Money(amount=position_value.amount * self.maintenance_margin_rate.value)