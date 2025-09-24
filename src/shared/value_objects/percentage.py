
from decimal import Decimal
from dataclasses import dataclass

@dataclass(frozen=True)
class Percentage:
    """
    Percentage value object.
    """
    value: Decimal
