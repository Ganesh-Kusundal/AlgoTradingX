#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Engine Core - Single Responsibility: Core engine orchestration
Extracted from unified_engine.py god class
"""

import logging
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from datetime import datetime

from src.domain.value_objects import TradingSymbol, Timestamp
from src.infrastructure.adapters.unified_strategy_interface import BaseStrategy, Signal
from src.domain.entities.trading.order_state_machine import Order, Fill

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class EngineConfig:
    """Immutable engine configuration."""
    run_id: str
    symbols: List[TradingSymbol]
    start_time: Timestamp
    end_time: Timestamp
    strategies: List[Dict[str, Any]]
    random_seed: int = 42


@dataclass
class EngineResults:
    """Results from engine execution."""
    config: EngineConfig
    signals: List[Signal] = None
    orders: List[Order] = None
    fills: List[Fill] = None
    execution_time: float = 0.0
    completed_at: Optional[Timestamp] = None
    
    def __post_init__(self):
        if self.signals is None:
            self.signals = []
        if self.orders is None:
            self.orders = []
        if self.fills is None:
            self.fills = []


class EngineCore:
    """
    SINGLE RESPONSIBILITY: Core engine orchestration only.
    
    This class ONLY handles:
    - Engine lifecycle management
    - Component coordination
    - Execution flow control
    
    It does NOT handle:
    - Data processing
    - Strategy execution
    - Order management
    - Portfolio management
    - Risk management
    """
    
    def __init__(self, 
                 data_processor: 'DataProcessor',
                 strategy_executor: 'StrategyExecutor', 
                 order_manager: 'OrderManager',
                 portfolio_manager: 'PortfolioManager',
                 risk_manager: 'RiskManager'):
        """
        Initialize engine core with injected dependencies.
        
        Args:
            data_processor: Handles data processing
            strategy_executor: Handles strategy execution
            order_manager: Handles order management
            portfolio_manager: Handles portfolio management
            risk_manager: Handles risk management
        """
        self.data_processor = data_processor
        self.strategy_executor = strategy_executor
        self.order_manager = order_manager
        self.portfolio_manager = portfolio_manager
        self.risk_manager = risk_manager
        
        logger.info("EngineCore initialized with dependency injection")
    
    def run(self, config: EngineConfig) -> EngineResults:
        """
        Execute trading engine with given configuration.
        
        Args:
            config: Engine configuration
            
        Returns:
            Engine execution results
        """
        logger.info(f"Starting engine execution: {config.run_id}")
        start_time = datetime.now()
        
        try:
            # Initialize components
            self._initialize_components(config)
            
            # Execute main loop
            results = self._execute_main_loop(config)
            
            # Finalize execution
            self._finalize_execution(config, results)
            
            execution_time = (datetime.now() - start_time).total_seconds()
            results.execution_time = execution_time
            
            logger.info(f"Engine execution completed: {config.run_id} in {execution_time:.2f}s")
            return results
            
        except Exception as e:
            logger.error(f"Engine execution failed: {config.run_id} - {str(e)}")
            raise
    
    def _initialize_components(self, config: EngineConfig):
        """Initialize all engine components."""
        logger.info("Initializing engine components...")
        
        # Initialize each component
        self.data_processor.initialize(config)
        self.strategy_executor.initialize(config)
        self.order_manager.initialize(config)
        self.portfolio_manager.initialize(config)
        self.risk_manager.initialize(config)
        
        logger.info("All components initialized")
    
    def _execute_main_loop(self, config: EngineConfig) -> EngineResults:
        """Execute the main trading loop."""
        logger.info("Starting main execution loop...")
        
        results = EngineResults(config=config)
        
        # Get data iterator
        data_iterator = self.data_processor.get_data_iterator(config)
        
        # Process each data point
        for data_point in data_iterator:
            # Process data point
            processed_data = self.data_processor.process_data_point(data_point)
            
            # Execute strategies
            signals = self.strategy_executor.execute_strategies(processed_data)
            results.signals.extend(signals)
            
            # Process signals into orders
            orders = self.order_manager.process_signals(signals)
            results.orders.extend(orders)
            
            # Execute orders
            fills = self.order_manager.execute_orders(orders)
            results.fills.extend(fills)
            
            # Update portfolio
            self.portfolio_manager.update_portfolio(fills)
            
            # Check risk limits
            risk_violations = self.risk_manager.check_risk_limits()
            if risk_violations:
                logger.warning(f"Risk violations detected: {risk_violations}")
                # Handle risk violations (stop trading, reduce positions, etc.)
                self._handle_risk_violations(risk_violations)
        
        logger.info("Main execution loop completed")
        return results
    
    def _finalize_execution(self, config: EngineConfig, results: EngineResults):
        """Finalize engine execution."""
        logger.info("Finalizing engine execution...")
        
        # Finalize each component
        self.data_processor.finalize()
        self.strategy_executor.finalize()
        self.order_manager.finalize()
        self.portfolio_manager.finalize()
        self.risk_manager.finalize()
        
        # Set completion timestamp
        results.completed_at = Timestamp.now()
        
        logger.info("Engine execution finalized")
    
    def _handle_risk_violations(self, violations: List[Dict[str, Any]]):
        """Handle risk violations."""
        logger.warning(f"Handling {len(violations)} risk violations")
        
        # Delegate to risk manager
        self.risk_manager.handle_violations(violations)


# Abstract interfaces for dependency injection
class DataProcessor:
    """Interface for data processing component."""
    
    def initialize(self, config: EngineConfig):
        """Initialize data processor."""
        pass
    
    def get_data_iterator(self, config: EngineConfig):
        """Get data iterator for processing."""
        pass
    
    def process_data_point(self, data_point):
        """Process a single data point."""
        pass
    
    def finalize(self):
        """Finalize data processor."""
        pass


class StrategyExecutor:
    """Interface for strategy execution component."""
    
    def initialize(self, config: EngineConfig):
        """Initialize strategy executor."""
        pass
    
    def execute_strategies(self, data):
        """Execute strategies on data."""
        pass
    
    def finalize(self):
        """Finalize strategy executor."""
        pass


class OrderManager:
    """Interface for order management component."""
    
    def initialize(self, config: EngineConfig):
        """Initialize order manager."""
        pass
    
    def process_signals(self, signals: List[Signal]) -> List[Order]:
        """Process signals into orders."""
        pass
    
    def execute_orders(self, orders: List[Order]) -> List[Fill]:
        """Execute orders."""
        pass
    
    def finalize(self):
        """Finalize order manager."""
        pass


class PortfolioManager:
    """Interface for portfolio management component."""
    
    def initialize(self, config: EngineConfig):
        """Initialize portfolio manager."""
        pass
    
    def update_portfolio(self, fills: List[Fill]):
        """Update portfolio with fills."""
        pass
    
    def finalize(self):
        """Finalize portfolio manager."""
        pass


class RiskManager:
    """Interface for risk management component."""
    
    def initialize(self, config: EngineConfig):
        """Initialize risk manager."""
        pass
    
    def check_risk_limits(self) -> List[Dict[str, Any]]:
        """Check risk limits."""
        pass
    
    def handle_violations(self, violations: List[Dict[str, Any]]):
        """Handle risk violations."""
        pass
    
    def finalize(self):
        """Finalize risk manager."""
        pass