from dataclasses import dataclass, field
from typing import Dict, Any

@dataclass(frozen=True)
class ValueObject:
    pass

@dataclass(frozen=True)
class StrategyConfig(ValueObject):
    """Strategy configuration with parameters and limits"""
    parameters: Dict[str, Any] = field(default_factory=dict)
    max_position_size: float = 100000.0
    max_leverage: float = 1.0
    risk_per_trade: float = 0.01  # 1% of portfolio
    max_daily_loss: float = 0.05  # 5% of portfolio
    enabled: bool = True
    
    def get_parameter(self, key: str, default=None):
        """Get configuration parameter"""
        return self.parameters.get(key, default)
        
    def update_parameter(self, key: str, value):
        """Update configuration parameter"""
        # In practice, this would require creating a new instance since it's frozen
        pass