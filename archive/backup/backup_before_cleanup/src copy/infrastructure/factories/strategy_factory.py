#!/usr/bin/env python3
"""
Strategy Factory - Extensible Factory Pattern
Implements Open/Closed Principle for strategy creation
"""

from abc import ABC, abstractmethod
from typing import Dict, Type, Any, List
from src.domain.services.trading.strategy_base import BaseStrategy
import logging

logger = logging.getLogger(__name__)


class IStrategyFactory(ABC):
    """Interface for strategy factories."""
    
    @abstractmethod
    def create_strategy(self, strategy_type: str, config: Dict[str, Any]) -> BaseStrategy:
        """Create strategy instance."""
        pass
    
    @abstractmethod
    def register_strategy(self, strategy_type: str, strategy_class: Type[BaseStrategy]) -> None:
        """Register new strategy type."""
        pass


class StrategyFactory(IStrategyFactory):
    """Extensible strategy factory."""
    
    def __init__(self):
        self._strategies: Dict[str, Type[BaseStrategy]] = {}
        self._register_default_strategies()
    
    def _register_default_strategies(self):
        """Register default strategy types."""
        # This would register default strategies
        logger.info("Registered default strategies")
    
    def create_strategy(self, strategy_type: str, config: Dict[str, Any]) -> BaseStrategy:
        """Create strategy instance."""
        if strategy_type not in self._strategies:
            raise ValueError(f"Unknown strategy type: {strategy_type}")
        
        strategy_class = self._strategies[strategy_type]
        return strategy_class(config)
    
    def register_strategy(self, strategy_type: str, strategy_class: Type[BaseStrategy]) -> None:
        """Register new strategy type."""
        self._strategies[strategy_type] = strategy_class
        logger.info(f"Registered strategy: {strategy_type} -> {strategy_class.__name__}")
    
    def list_available_strategies(self) -> List[str]:
        """List all available strategy types."""
        return list(self._strategies.keys())


# Global factory instance
strategy_factory = StrategyFactory()
