#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Backtest Clock Component - Single Responsibility
Extracted from unified_engine.py God class
"""

from datetime import datetime, timedelta
from typing import Optional
import logging

from src.domain.value_objects import Timestamp
from .engine_config import ReplaySpeed

logger = logging.getLogger(__name__)


class BacktestClock:
    """
    SINGLE RESPONSIBILITY: Manage backtest time progression.
    
    This component ONLY handles time progression in backtests.
    It does NOT handle data, orders, or portfolio logic.
    """
    
    def __init__(self, start_time: Timestamp, end_time: Timestamp, speed: ReplaySpeed = ReplaySpeed.FAST):
        """Initialize backtest clock."""
        self.start_time = start_time
        self.end_time = end_time
        self.current_time = start_time
        self.speed = speed
        self._step_size = timedelta(minutes=1)  # Default 1-minute steps
        
        logger.info(f"BacktestClock initialized: {start_time} to {end_time}, speed: {speed}")
    
    def advance(self, step_size: Optional[timedelta] = None) -> Timestamp:
        """Advance clock by step size."""
        if step_size is None:
            step_size = self._step_size
            
        self.current_time = Timestamp(self.current_time.value + step_size)
        return self.current_time
    
    def get_current_time(self) -> Timestamp:
        """Get current backtest time."""
        return self.current_time
    
    def is_finished(self) -> bool:
        """Check if backtest time period is complete."""
        return self.current_time >= self.end_time
    
    def get_progress(self) -> float:
        """Get backtest progress as percentage (0.0 to 1.0)."""
        total_duration = (self.end_time.value - self.start_time.value).total_seconds()
        current_duration = (self.current_time.value - self.start_time.value).total_seconds()
        
        if total_duration <= 0:
            return 1.0
            
        return min(1.0, max(0.0, current_duration / total_duration))
    
    def reset(self) -> None:
        """Reset clock to start time."""
        self.current_time = self.start_time
        logger.info("BacktestClock reset to start time")
    
    def set_step_size(self, step_size: timedelta) -> None:
        """Set the time step size for advancement."""
        self._step_size = step_size
        logger.debug(f"BacktestClock step size set to: {step_size}")
    
    def skip_to(self, target_time: Timestamp) -> None:
        """Skip directly to target time (within bounds)."""
        if target_time < self.start_time:
            target_time = self.start_time
        elif target_time > self.end_time:
            target_time = self.end_time
            
        self.current_time = target_time
        logger.debug(f"BacktestClock skipped to: {target_time}")

