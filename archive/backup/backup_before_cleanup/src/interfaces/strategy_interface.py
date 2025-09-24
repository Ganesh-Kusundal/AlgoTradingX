#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Strategy interface definitions."""

from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional
from datetime import datetime

class StrategyInterface(ABC):
    """Interface for trading strategies."""

    @abstractmethod
    def get_strategy_info(self) -> Dict[str, Any]:
        """Get strategy metadata."""
        pass

    @abstractmethod
    def calculate_signals(self, market_data: Any) -> List[Dict[str, Any]]:
        """Calculate trading signals based on market data."""
        pass

    @abstractmethod
    def update_parameters(self, params: Dict[str, Any]) -> None:
        """Update strategy parameters."""
        pass

    @abstractmethod
    def is_active(self) -> bool:
        """Check if strategy is currently active."""
        pass
