
from dataclasses import dataclass

@dataclass(frozen=True)
class BackpressureConfig:
    max_symbols_observed: int = 50
    max_signals_per_minute: int = 10
    buffer_size: int = 1000
