#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DataManager - Data Management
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


class DataManager:
    """
    SINGLE RESPONSIBILITY: Data Management
    
    This class handles only data management concerns.
    Extracted from UnifiedEngine to improve maintainability and testability.
    """
    
    def __init__(self, config: Dict[str, Any]):
        """Initialize datamanager."""
        self.config = config
        logger.info(f"DataManager initialized")
    
    def _create_data_gateway(self) -> DataGateway:
        """Create appropriate data gateway for mode."""
        if self.mode == EngineMode.BACKTEST:
            return DuckDBDataGateway(self.config.get('database_path', 'data/trading.db'))
        else:
            # Would integrate with live data sources
            return DuckDBDataGateway()

    def _get_market_data_at_time(
        self,
        symbols: List[TradingSymbol],
        timestamp: Timestamp
    ) -> Dict[str, Dict[str, Any]]:
        """Get market data at specific timestamp."""
        # This would query the data gateway for data at timestamp
        # For now, return placeholder
        return {}

    def _create_bar_from_data(
        self,
        symbol: TradingSymbol,
        data: Dict[str, Any],
        timestamp: Timestamp
    ) -> Optional[Bar]:
        """Create Bar from market data."""
        # For now, return None - would need actual data
        return None

    def _save_results(self) -> None:
        """Save run results to disk."""
        if not self.run_results:
            return

        # Create results directory
        results_dir = Path("data/runs") / self.run_results.config.run_id
        results_dir.mkdir(parents=True, exist_ok=True)

        # Save configuration
        config_file = results_dir / "config.json"
        with open(config_file, 'w') as f:
            json.dump(self.run_results.config.to_dict(), f, indent=2)

        # Save results
        results_file = results_dir / "results.json"
        with open(results_file, 'w') as f:
            json.dump({
                'signals_count': len(self.run_results.signals),
                'orders_count': len(self.run_results.orders),
                'fills_count': len(self.run_results.fills),
                'portfolio_history_count': len(self.run_results.portfolio_history),
                'performance_metrics': self.run_results.performance_metrics,
                'execution_time': self.run_results.execution_time
            }, f, indent=2)

        print(f"Results saved to {results_dir}")

