from decimal import Decimal
from dataclasses import dataclass

@dataclass(frozen=True)
class Quantity:
    """
    Quantity value object with lot size validation.
    """
    value: Decimal
    lot_size: int = 1

    def __post_init__(self):
        if self.value % self.lot_size != 0:
            raise ValueError(f"Invalid quantity {self.value} for lot size {self.lot_size}")

    @classmethod
    def zero(cls) -> 'Quantity':
        return cls(value=Decimal('0'))