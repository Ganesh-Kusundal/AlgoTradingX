from enum import Enum

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ConfigurationManager - Configuration Management
Extracted from UnifiedEngine to follow Single Responsibility Principle
"""

import abc
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional, Iterator, Union, Callable
from dataclasses import dataclass, field
from datetime import datetime, timedelta
import hashlib
import json
import os
from pathlib import Path
from src.domain.value_objects import TradingSymbol, Timestamp, Price, Quantity
from src.config.constants import TradingConstants
from src.domain.exceptions import TradingSystemError
from src.infrastructure.adapters.unified_strategy_interface import BaseStrategy, StrategyContext, Signal, Bar, Tick, Order, SignalType, OrderType, TimeInForce
from src.infrastructure.adapters.unified_data_gateway import DataGateway, DuckDBDataGateway, BarBuilder, MarketDataPoint, Timeframe, DataMode, DataSubscription
from src.domain.services.risk.cost_slippage_modeling import SlippageModel, CostModel, FillSimulator, MicrostructureModel
from src.domain.entities.trading.order_state_machine import OrderStateMachine, CommandDeduplicator, OrderValidator, OrderCommand, Order, Fill
from src.domain.entities.portfolio.production_portfolio import Portfolio, RiskManager, PositionSizer

import logging

logger = logging.getLogger(__name__)


class ConfigurationManager:
    """
    SINGLE RESPONSIBILITY: Configuration Management
    
    This class handles only configuration management concerns.
    Extracted from UnifiedEngine to improve maintainability and testability.
    """
    
    def __init__(self, config: Dict[str, Any]):
        """Initialize configurationmanager."""
        self.config = config
        logger.info(f"ConfigurationManager initialized")
    
    self.config = config
    self.mode = EngineMode(config.get('mode', 'backtest'))

    # Initialize components
    self.data_gateway = self._create_data_gateway()
    self.order_machine = OrderStateMachine()
    self.portfolio = self._create_portfolio()
    self.risk_manager = self.portfolio.risk_manager
    self.strategies: List[BaseStrategy] = []

    # Backtest-specific components
    self.snapshot_manager = DeterministicSnapshot()
    self.clock = None
    self.run_results: Optional[RunResults] = None

    # Performance tracking
    self.start_time = None
    self.metrics = {}

    def _calculate_config_hash(self) -> str:
        """Calculate hash of current configuration."""
        config_str = json.dumps(self.config, sort_keys=True)
        return hashlib.sha256(config_str.encode()).hexdigest()[:16]

