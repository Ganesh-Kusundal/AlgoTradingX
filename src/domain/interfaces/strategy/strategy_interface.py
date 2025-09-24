#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Strategy Domain Interface

Pure domain interface defining the essential contract for trading strategies.
Canonical interface replacing all duplicate strategy base classes.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from .trading_signal import TradingSignal
from .strategy_context import StrategyContext
from .market_data import Bar, Tick


class IStrategy(ABC):
    """
    Pure domain interface for trading strategies.
    
    Defines the essential contract that ALL trading strategies must implement,
    regardless of their technical implementation or execution environment.
    
    This is the SINGLE SOURCE OF TRUTH for strategy behavior.
    """
    
    @property
    @abstractmethod
    def strategy_id(self) -> str:
        """
        Return unique strategy identifier.
        
        Returns:
            Strategy ID (e.g., 'moving_average_crossover_v1')
        """
        pass
    
    @property
    @abstractmethod
    def strategy_name(self) -> str:
        """
        Return human-readable strategy name.
        
        Returns:
            Strategy name (e.g., 'Moving Average Crossover')
        """
        pass
    
    @property
    @abstractmethod
    def required_warmup_periods(self) -> int:
        """
        Return minimum data periods required before strategy can generate signals.
        
        Returns:
            Number of periods needed for warmup
        """
        pass
    
    @abstractmethod
    def initialize(self, context: StrategyContext) -> None:
        """
        Initialize strategy state and parameters.
        
        Called once when strategy is first created or trading session begins.
        Use this for setting up indicators, loading configuration, etc.
        
        Args:
            context: Strategy execution context with configuration and services
            
        Raises:
            ValueError: If context or configuration is invalid
        """
        pass
    
    @abstractmethod
    def on_bar(self, bar: Bar, context: StrategyContext) -> List[TradingSignal]:
        """
        Process OHLCV bar data and generate trading signals.
        
        This is the PRIMARY strategy logic that must behave identically
        across backtest, paper trading, and live trading environments.
        
        Args:
            bar: OHLCV bar with price and volume data
            context: Current strategy execution context
            
        Returns:
            List of trading signals (can be empty)
            
        Raises:
            ValueError: If bar data is invalid
        """
        pass
    
    @abstractmethod
    def on_tick(self, tick: Tick, context: StrategyContext) -> List[TradingSignal]:
        """
        Process tick data and generate trading signals.
        
        Optional method for strategies that need tick-level precision.
        Default implementation can return empty list if not needed.
        
        Args:
            tick: Individual price/volume tick
            context: Current strategy execution context
            
        Returns:
            List of trading signals (can be empty)
        """
        pass
    
    @abstractmethod
    def validate_parameters(self) -> bool:
        """
        Validate strategy parameters and configuration.
        
        Returns:
            True if parameters are valid, False otherwise
        """
        pass
    
    @abstractmethod
    def get_required_data_fields(self) -> List[str]:
        """
        Get list of required data fields for this strategy.
        
        Returns:
            List of required field names (e.g., ['open', 'high', 'low', 'close', 'volume'])
        """
        pass
    
    @abstractmethod
    def get_strategy_metadata(self) -> Dict[str, Any]:
        """
        Get strategy metadata and configuration information.
        
        Returns:
            Dictionary containing strategy metadata
        """
        pass
    
    def reset(self) -> None:
        """
        Reset strategy state to initial conditions.
        
        Called when restarting backtests or switching contexts.
        Default implementation does nothing - override if needed.
        """
        pass
    
    def on_signal_executed(self, signal: TradingSignal, execution_result: Dict[str, Any]) -> None:
        """
        Callback when strategy signal has been executed.
        
        Allows strategy to update internal state based on execution feedback.
        Default implementation does nothing - override if needed.
        
        Args:
            signal: The original signal that was executed
            execution_result: Result of signal execution (order info, fill details, etc.)
        """
        pass
    
    def get_strategy_state(self) -> Dict[str, Any]:
        """
        Get current strategy internal state for debugging/monitoring.
        
        Returns:
            Dictionary representing strategy state
        """
        return {
            'strategy_id': self.strategy_id,
            'strategy_name': self.strategy_name,
            'required_warmup_periods': self.required_warmup_periods,
            'parameters_valid': self.validate_parameters()
        }

