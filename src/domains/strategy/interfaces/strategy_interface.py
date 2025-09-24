#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Strategy Interface

Core strategy contract (generate signals)
"""

from abc import ABC, abstractmethod
from src.domains.strategy.models.trading_signal import TradingSignal

class StrategyInterface(ABC):
    @abstractmethod
    def generate_signal(self, market_data) -> TradingSignal:
        pass
        
    @abstractmethod
    def should_exit_position(self, position, market_data) -> bool:
        pass