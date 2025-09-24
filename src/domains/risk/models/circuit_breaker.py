from dataclasses import dataclass, field
from datetime import datetime
from src.shared.value_objects.money import Money

@dataclass
class Entity:
    pass

@dataclass
class CircuitBreaker(Entity):
    breaker_type: str
    threshold: Money
    current_value: Money = field(default_factory=Money.zero)
    triggered: bool = False
    triggered_at: datetime = None
    
    def update_value(self, new_value: Money):
        """Update the current value and check if threshold is breached"""
        self.current_value = new_value
        if self.current_value.amount >= self.threshold.amount and not self.triggered:
            self.triggered = True
            self.triggered_at = datetime.now()
            
    def reset(self):
        """Reset the circuit breaker"""
        self.current_value = Money.zero()
        self.triggered = False
        self.triggered_at = None
        
    def is_triggered(self) -> bool:
        """Check if circuit breaker is triggered"""
        return self.triggered