from dataclasses import dataclass
from datetime import datetime
from src.shared.value_objects.identifiers import StrategyId, SignalId

@dataclass
class ExecutionContext:
    """Execution context for trading operations"""
    strategy_id: StrategyId
    signal_id: SignalId
    timestamp: datetime
    # Additional context fields as needed