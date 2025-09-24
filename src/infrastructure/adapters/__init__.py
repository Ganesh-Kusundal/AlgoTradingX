#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Engine Components - Clean Architecture Implementation

This package contains focused components extracted from the God class unified_engine.py.
Each component follows the Single Responsibility Principle.

Components:
- engine_config: Configuration and results management
- backtest_clock: Time progression for backtests
- snapshot_manager: Deterministic data snapshots
- clean_unified_engine: Refactored engine coordinator

Usage:
    from src.infrastructure.adapters import CleanUnifiedEngine
    from src.infrastructure.adapters.registry_manager import create_registry_manager
    
    registry = create_registry_manager()
    engine = CleanUnifiedEngine(config, registry)
"""

from .engine_config import EngineMode, ReplaySpeed, RunConfig, RunResults
from .backtest_clock import BacktestClock
from .snapshot_manager import DeterministicSnapshot
from .clean_unified_engine import UnifiedEngine as CleanUnifiedEngine

__all__ = [
    'EngineMode',
    'ReplaySpeed', 
    'RunConfig',
    'RunResults',
    'BacktestClock',
    'DeterministicSnapshot',
    'CleanUnifiedEngine'
]

