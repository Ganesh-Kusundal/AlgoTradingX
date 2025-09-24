from dataclasses import dataclass, field
from decimal import Decimal
from src.shared.value_objects.money import Money

@dataclass(frozen=True)
class ValueObject:
    pass

@dataclass(frozen=True)
class ExposureCalculation(ValueObject):
    gross_exposure: Money = field(default_factory=Money.zero)
    net_exposure: Money = field(default_factory=Money.zero)
    sector_exposures: dict = field(default_factory=dict)
    
    def add_position(self, symbol_id, position_value: Money, sector: str = None):
        """Add a position to exposure calculation"""
        self.gross_exposure += position_value
        self.net_exposure += position_value  # Simplified, would need direction in real implementation
        
        if sector:
            if sector not in self.sector_exposures:
                self.sector_exposures[sector] = Money.zero()
            self.sector_exposures[sector] += position_value