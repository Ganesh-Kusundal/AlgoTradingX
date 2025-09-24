
from dataclasses import dataclass, field
from typing import Optional
from src.shared.value_objects.quantity import Quantity

@dataclass
class SlippageModel:
    pass

@dataclass
class NoSlippage(SlippageModel):
    pass

@dataclass
class LatencyModel:
    pass

@dataclass
class ZeroLatency(LatencyModel):
    pass

@dataclass(frozen=True)
class FillPolicy:
    """Execution policy for backtest/live parity"""
    allow_partial_fills: bool = True
    min_fill_quantity: Optional[Quantity] = None
    slippage_model: 'SlippageModel' = field(default_factory=lambda: NoSlippage())
    latency_model: 'LatencyModel' = field(default_factory=lambda: ZeroLatency())
