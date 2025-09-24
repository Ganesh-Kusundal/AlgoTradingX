#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Strategy Commands Port

StartStrategy, RunBacktest commands
"""

from abc import ABC, abstractmethod
from src.domains.strategy.models.strategy import Strategy

class StrategyCommands(ABC):
    @abstractmethod
    def start_strategy(self, strategy: Strategy) -> bool:
        pass
        
    @abstractmethod
    def run_backtest(self, strategy: Strategy, config) -> dict:
        pass