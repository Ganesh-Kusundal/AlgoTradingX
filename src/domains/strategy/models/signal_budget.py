from dataclasses import dataclass

@dataclass(frozen=True)
class ValueObject:
    pass

@dataclass(frozen=True)
class SignalBudget(ValueObject):
    max_signals_per_day: int = 50
    max_signals_per_hour: int = 10
    cooldown_minutes: int = 5     # Minimum time between signals