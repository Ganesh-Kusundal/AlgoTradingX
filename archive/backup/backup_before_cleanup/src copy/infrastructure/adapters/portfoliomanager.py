#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PortfolioManager - Portfolio Management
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


class PortfolioManager:
    """
    SINGLE RESPONSIBILITY: Portfolio Management
    
    This class handles only portfolio management concerns.
    Extracted from UnifiedEngine to improve maintainability and testability.
    """
    
    def __init__(self, config: Dict[str, Any]):
        """Initialize portfoliomanager."""
        self.config = config
        logger.info(f"PortfolioManager initialized")
    
    def _create_portfolio(self) -> Portfolio:
        """Create portfolio with risk management."""
        initial_cash = self.config.get('initial_cash', 1000000)
        return Portfolio(initial_cash, self.config)

    def _update_portfolio_metrics(self) -> None:
        """Update portfolio metrics."""
        if self.run_results:
            self.run_results.portfolio_history.append({
                'timestamp': datetime.now().isoformat(),
                'total_value': float(self.portfolio.total_value.amount),
                'cash': float(self.portfolio.cash.amount),
                'positions_count': len(self.portfolio.positions)
            })

