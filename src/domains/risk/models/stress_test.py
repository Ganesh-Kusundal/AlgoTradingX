from dataclasses import dataclass, field
from typing import Dict
from src.shared.value_objects.money import Money
from src.shared.value_objects.percentage import Percentage

@dataclass(frozen=True)
class ValueObject:
    pass

@dataclass(frozen=True)
class StressTest(ValueObject):
    scenario_name: str
    market_shock: Percentage = field(default_factory=Percentage.zero)
    correlation_change: Percentage = field(default_factory=Percentage.zero)
    liquidity_shock: Percentage = field(default_factory=Percentage.zero)
    expected_portfolio_impact: Money = field(default_factory=Money.zero)
    stress_results: Dict[str, Money] = field(default_factory=dict)
    
    def apply_stress(self, portfolio):
        """Apply stress scenario to portfolio and calculate impact"""
        # Implementation here
        pass
        
    def get_impact_report(self):
        """Generate stress test impact report"""
        # Implementation here
        pass