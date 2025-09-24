
from typing import List, Dict, Any
import logging

from ..interfaces.strategy_interface import StrategyInterface

logger = logging.getLogger(__name__)

class StrategyManager:
    """Manages trading strategies with proper separation of concerns."""
    def __init__(self):
        self.strategies: List[StrategyInterface] = []
        self.active_strategies: List[StrategyInterface] = []
        self.performance_metrics = {}

    def add_strategy(self, strategy: StrategyInterface) -> None:
        """Add strategy to manager."""
        self.strategies.append(strategy)
        self.active_strategies.append(strategy)
        logger.info(f"Added strategy: {strategy.get_strategy_info()['name']}")

    def remove_strategy(self, strategy_name: str) -> bool:
        """Remove strategy from manager."""
        for i, strategy in enumerate(self.strategies):
            if strategy.get_strategy_info()['name'] == strategy_name:
                self.strategies.pop(i)
                if strategy in self.active_strategies:
                    self.active_strategies.remove(strategy)
                logger.info(f"Removed strategy: {strategy_name}")
                return True
        return False

    def activate_strategy(self, strategy_name: str) -> bool:
        """Activate a strategy."""
        for strategy in self.strategies:
            if strategy.get_strategy_info()['name'] == strategy_name:
                if strategy not in self.active_strategies:
                    self.active_strategies.append(strategy)
                    logger.info(f"Activated strategy: {strategy_name}")
                return True
        return False

    def deactivate_strategy(self, strategy_name: str) -> bool:
        """Deactivate a strategy."""
        for i, strategy in enumerate(self.active_strategies):
            if strategy.get_strategy_info()['name'] == strategy_name:
                self.active_strategies.pop(i)
                logger.info(f"Deactivated strategy: {strategy_name}")
                return True
        return False

    async def process_market_event(self, event: Any) -> List[Any]:
        """Process market event with all active strategies."""
        signals = []

        for strategy in self.active_strategies:
            try:
                strategy_signals = await strategy.calculate_signals(event)
                signals.extend(strategy_signals)
            except Exception as e:
                logger.error(f"Strategy {strategy.get_strategy_info()['name']} failed: {e}")

        return signals

    def get_strategy_metrics(self) -> Dict[str, Any]:
        """Get performance metrics for all strategies."""
        return {
            'total_strategies': len(self.strategies),
            'active_strategies': len(self.active_strategies),
            'performance_metrics': self.performance_metrics
        }
