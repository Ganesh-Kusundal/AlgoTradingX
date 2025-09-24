
from dataclasses import dataclass

@dataclass(frozen=True)
class LatencyModel:
    order_ack_delay_ms: int = 50
    fill_delay_ms: int = 100
