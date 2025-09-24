from decimal import Decimal
from dataclasses import dataclass

@dataclass(frozen=True)
class Price:
    """
    Price value object with tick size enforcement.
    """
    value: Decimal
    tick_size: Decimal = Decimal("0.05")  # NSE default

    def __post_init__(self):
        # Round to valid tick size
        remainder = self.value % self.tick_size
        if remainder != 0:
            raise ValueError(f"Invalid price {self.value} for tick size {self.tick_size}")