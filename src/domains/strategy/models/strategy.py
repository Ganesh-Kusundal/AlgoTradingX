from dataclasses import dataclass, field
from datetime import datetime
from src.shared.value_objects.identifiers import StrategyId
from src.domains.strategy.models.strategy_config import StrategyConfig
from src.domains.strategy.models.signal_budget import SignalBudget
from src.domains.strategy.models.cutoff_rules import CutoffRules
from src.domains.strategy.models.backpressure import BackpressureConfig

class StrategyState:
    ACTIVE = "ACTIVE"
    PAUSED = "PAUSED"
    INACTIVE = "INACTIVE"

@dataclass
class AggregateRoot:
    pass

@dataclass
class Strategy(AggregateRoot):
    strategy_id: StrategyId
    strategy_config: StrategyConfig
    signal_budget: SignalBudget
    cutoff_rules: CutoffRules
    backpressure_config: BackpressureConfig
    state: str = StrategyState.INACTIVE
    signals_generated_today: int = 0
    
    def can_generate_signal(self, current_time: datetime) -> bool:
        """Check if strategy can generate signal based on all constraints"""
        
        # Time cutoff check (e.g., no signals after 14:50)
        if not self.cutoff_rules.allows_signal_at(current_time):
            return False
            
        # Daily signal budget check
        if self.signals_generated_today >= self.signal_budget.max_signals_per_day:
            return False
            
        # Cooldown check  
        if self._in_cooldown_period(current_time):
            return False
            
        return True
    
    def _in_cooldown_period(self, current_time: datetime) -> bool:
        """Check if strategy is in cooldown period"""
        # Implementation would check against last signal time and cooldown duration
        return False
        
    def generate_signal(self, signal_data):
        """Generate signal with validation and rate limiting"""
        assert self.can_generate_signal(signal_data.timestamp)
        
        # Implementation here
        self.signals_generated_today += 1
        return signal_data