#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Strategy Executor - Single Responsibility: Strategy execution only
Extracted from unified_engine.py god class
"""

import logging
from typing import List, Dict, Any, Optional
from datetime import datetime

from src.domain.value_objects import TradingSymbol, Timestamp
from src.infrastructure.adapters.engine_core import EngineConfig, StrategyExecutor
from src.infrastructure.adapters.unified_strategy_interface import BaseStrategy, Signal, Bar, StrategyContext

logger = logging.getLogger(__name__)


class TradingStrategyExecutor(StrategyExecutor):
    """
    SINGLE RESPONSIBILITY: Strategy execution only.
    
    This class ONLY handles:
    - Strategy initialization and management
    - Strategy execution on market data
    - Signal generation and validation
    
    It does NOT handle:
    - Data processing
    - Order management
    - Portfolio management
    - Risk management
    """
    
    def __init__(self):
        """Initialize strategy executor."""
        self._strategies: List[BaseStrategy] = []
        self._strategy_contexts: Dict[str, StrategyContext] = {}
        self._initialized = False
        self._current_config: Optional[EngineConfig] = None
        
        logger.info("TradingStrategyExecutor initialized")
    
    def initialize(self, config: EngineConfig):
        """Initialize strategy executor with configuration."""
        self._current_config = config
        self._initialized = True
        
        # Initialize strategies
        self._initialize_strategies(config)
        
        logger.info(f"Strategy executor initialized with {len(self._strategies)} strategies")
    
    def execute_strategies(self, data: Dict[str, Any]) -> List[Signal]:
        """
        Execute strategies on processed data.
        
        Args:
            data: Processed market data
            
        Returns:
            List[Signal]: Generated trading signals
        """
        if not self._initialized:
            raise RuntimeError("Strategy executor not initialized")
        
        signals = []
        
        try:
            # Convert data to Bar format
            bar = self._data_to_bar(data)
            
            # Execute each strategy
            for strategy in self._strategies:
                try:
                    # Get strategy context
                    context = self._get_strategy_context(strategy.strategy_id)
                    
                    # Execute strategy
                    strategy_signals = strategy.on_bar(bar, context)
                    
                    # Validate and add signals
                    for signal in strategy_signals:
                        if self._validate_signal(signal):
                            signals.append(signal)
                        else:
                            logger.warning(f"Invalid signal from {strategy.strategy_id}: {signal}")
                
                except Exception as e:
                    logger.error(f"Strategy execution failed for {strategy.strategy_id}: {str(e)}")
                    continue
            
            if signals:
                logger.info(f"Generated {len(signals)} signals from {len(self._strategies)} strategies")
            
            return signals
            
        except Exception as e:
            logger.error(f"Strategy execution failed: {str(e)}")
            raise
    
    def _initialize_strategies(self, config: EngineConfig):
        """Initialize strategies from configuration."""
        logger.info("Initializing strategies...")
        
        self._strategies.clear()
        self._strategy_contexts.clear()
        
        for strategy_config in config.strategies:
            try:
                # Create strategy instance
                strategy = self._create_strategy(strategy_config)
                
                # Initialize strategy
                strategy_context = StrategyContext(
                    strategy_id=strategy.strategy_id,
                    symbols=config.symbols,
                    start_time=config.start_time,
                    end_time=config.end_time,
                    config=strategy_config
                )
                
                strategy.on_start(strategy_context)
                
                # Store strategy and context
                self._strategies.append(strategy)
                self._strategy_contexts[strategy.strategy_id] = strategy_context
                
                logger.info(f"Initialized strategy: {strategy.strategy_id}")
                
            except Exception as e:
                logger.error(f"Failed to initialize strategy {strategy_config.get('name', 'unknown')}: {str(e)}")
                continue
    
    def _create_strategy(self, strategy_config: Dict[str, Any]) -> BaseStrategy:
        """
        Create strategy instance from configuration.
        
        Args:
            strategy_config: Strategy configuration
            
        Returns:
            BaseStrategy: Strategy instance
        """
        strategy_name = strategy_config.get('name')
        strategy_class = strategy_config.get('class')
        
        if not strategy_name or not strategy_class:
            raise ValueError("Strategy configuration must include 'name' and 'class'")
        
        # Import strategy class
        try:
            module_path, class_name = strategy_class.rsplit('.', 1)
            module = __import__(module_path, fromlist=[class_name])
            strategy_class_obj = getattr(module, class_name)
        except Exception as e:
            raise ValueError(f"Failed to import strategy class {strategy_class}: {str(e)}")
        
        # Create strategy instance
        strategy_id = strategy_config.get('id', strategy_name)
        strategy_params = strategy_config.get('parameters', {})
        
        return strategy_class_obj(strategy_id, strategy_params)
    
    def _data_to_bar(self, data: Dict[str, Any]) -> Bar:
        """
        Convert processed data to Bar format.
        
        Args:
            data: Processed market data
            
        Returns:
            Bar: Market data bar
        """
        return Bar(
            symbol=data['symbol'],
            timestamp=data['timestamp'],
            open=data['open'],
            high=data['high'],
            low=data['low'],
            close=data['close'],
            volume=data['volume']
        )
    
    def _get_strategy_context(self, strategy_id: str) -> StrategyContext:
        """
        Get strategy context.
        
        Args:
            strategy_id: Strategy identifier
            
        Returns:
            StrategyContext: Strategy context
        """
        if strategy_id not in self._strategy_contexts:
            raise ValueError(f"Strategy context not found: {strategy_id}")
        
        return self._strategy_contexts[strategy_id]
    
    def _validate_signal(self, signal: Signal) -> bool:
        """
        Validate trading signal.
        
        Args:
            signal: Trading signal
            
        Returns:
            bool: True if valid, False otherwise
        """
        try:
            # Check required fields
            if not signal.symbol or not signal.timestamp:
                return False
            
            # Check signal type
            if signal.signal_type not in ['BUY', 'SELL', 'HOLD', 'EXIT']:
                return False
            
            # Check strength
            if not (0.0 <= signal.strength <= 1.0):
                return False
            
            return True
            
        except Exception:
            return False
    
    def finalize(self):
        """Finalize strategy executor."""
        if self._initialized:
            logger.info("Finalizing strategies...")
            
            # Finalize each strategy
            for strategy in self._strategies:
                try:
                    context = self._strategy_contexts[strategy.strategy_id]
                    strategy.on_end(context)
                except Exception as e:
                    logger.error(f"Failed to finalize strategy {strategy.strategy_id}: {str(e)}")
            
            # Clear state
            self._strategies.clear()
            self._strategy_contexts.clear()
            self._initialized = False
            self._current_config = None
            
            logger.info("Strategy executor finalized")