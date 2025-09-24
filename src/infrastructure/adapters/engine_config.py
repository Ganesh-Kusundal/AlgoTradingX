#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Engine Configuration Components - Single Responsibility
Extracted from unified_engine.py God class
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from datetime import datetime
import hashlib
import json

from src.domain.value_objects import TradingSymbol, Timestamp


class EngineMode(str, Enum):
    """Engine execution modes."""
    BACKTEST = "backtest"
    PAPER = "paper"
    LIVE = "live"


class ReplaySpeed(str, Enum):
    """Backtest replay speeds."""
    REAL_TIME = "real_time"  # 1x speed
    FAST = "fast"  # As fast as possible
    SLOW = "slow"  # Slower than real time for debugging


@dataclass(frozen=True)
class RunConfig:
    """Configuration for a trading run."""
    run_id: str
    mode: EngineMode
    symbols: List[TradingSymbol]
    start_time: Timestamp
    end_time: Timestamp
    strategies: List[Dict[str, Any]]
    data_config: Dict[str, Any] = field(default_factory=dict)
    risk_config: Dict[str, Any] = field(default_factory=dict)
    execution_config: Dict[str, Any] = field(default_factory=dict)
    snapshot_id: Optional[str] = None
    config_hash: Optional[str] = None
    random_seed: int = 42
    
    def calculate_hash(self) -> str:
        """Calculate deterministic hash of configuration."""
        config_dict = {
            'symbols': [str(s) for s in self.symbols],
            'start_time': str(self.start_time),
            'end_time': str(self.end_time),
            'strategies': self.strategies,
            'data_config': self.data_config,
            'risk_config': self.risk_config,
            'execution_config': self.execution_config,
            'random_seed': self.random_seed
        }
        
        config_json = json.dumps(config_dict, sort_keys=True)
        return hashlib.sha256(config_json.encode()).hexdigest()[:16]


@dataclass
class RunResults:
    """Results from a trading run."""
    config: RunConfig
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    total_trades: int = 0
    total_pnl: float = 0.0
    max_drawdown: float = 0.0
    sharpe_ratio: float = 0.0
    signals_generated: int = 0
    orders_placed: int = 0
    fills_executed: int = 0
    errors: List[str] = field(default_factory=list)
    metrics: Dict[str, Any] = field(default_factory=dict)
    
    def add_error(self, error: str) -> None:
        """Add error to results."""
        self.errors.append(f"{datetime.now()}: {error}")
    
    def update_metrics(self, metrics: Dict[str, Any]) -> None:
        """Update performance metrics."""
        self.metrics.update(metrics)

