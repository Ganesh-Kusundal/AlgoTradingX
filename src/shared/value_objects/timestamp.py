
from datetime import datetime
from zoneinfo import ZoneInfo
from dataclasses import dataclass

@dataclass(frozen=True)
class Timestamp:
    """
    Timestamp value object with timezone awareness.
    """
    value: datetime

    def __post_init__(self):
        if self.value.tzinfo is None:
            raise ValueError("Timestamp must be timezone-aware")
