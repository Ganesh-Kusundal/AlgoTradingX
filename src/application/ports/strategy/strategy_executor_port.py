#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Strategy Executor Port

Application-level interface for strategy execution operations.
Defines what the application layer needs from strategy execution.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from datetime import datetime

from src.domain.interfaces.strategy import IStrategy, TradingSignal, StrategyContext, Bar, Tick


class StrategyExecutorPort(ABC):
    """
    Application port for strategy execution operations.
    
    Defines strategy execution capabilities needed by use cases,
    without specifying implementation details.
    """
    
    @abstractmethod
    async def execute_strategy_on_bar(self, 
                                     strategy: IStrategy,
                                     bar: Bar,
                                     context: StrategyContext) -> List[TradingSignal]:
        """
        Execute strategy with bar data and return signals.
        
        Args:
            strategy: Strategy instance to execute
            bar: Market bar data
            context: Execution context
            
        Returns:
            List of generated trading signals
        """
        pass
    
    @abstractmethod
    async def execute_strategy_on_tick(self,
                                      strategy: IStrategy, 
                                      tick: Tick,
                                      context: StrategyContext) -> List[TradingSignal]:
        """
        Execute strategy with tick data and return signals.
        
        Args:
            strategy: Strategy instance to execute
            tick: Market tick data
            context: Execution context
            
        Returns:
            List of generated trading signals
        """
        pass
    
    @abstractmethod
    async def execute_multiple_strategies(self,
                                         strategies: List[IStrategy],
                                         bar: Bar,
                                         context: StrategyContext) -> Dict[str, List[TradingSignal]]:
        """
        Execute multiple strategies concurrently with same market data.
        
        Args:
            strategies: List of strategy instances
            bar: Market bar data
            context: Execution context
            
        Returns:
            Dictionary mapping strategy_id to generated signals
        """
        pass
    
    @abstractmethod
    async def validate_strategy_execution(self,
                                         strategy: IStrategy,
                                         context: StrategyContext) -> Dict[str, Any]:
        """
        Validate that strategy can execute in given context.
        
        Args:
            strategy: Strategy to validate
            context: Execution context
            
        Returns:
            Validation result with details
        """
        pass
    
    @abstractmethod
    async def initialize_strategy(self,
                                 strategy: IStrategy,
                                 context: StrategyContext) -> bool:
        """
        Initialize strategy for execution.
        
        Args:
            strategy: Strategy to initialize
            context: Initialization context
            
        Returns:
            True if initialization successful
        """
        pass
    
    @abstractmethod
    async def reset_strategy(self, strategy: IStrategy) -> bool:
        """
        Reset strategy to initial state.
        
        Args:
            strategy: Strategy to reset
            
        Returns:
            True if reset successful
        """
        pass

