#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Backtest Runner Interface

Backtesting execution contracts
"""

from abc import ABC, abstractmethod
from src.domains.strategy.models.strategy import Strategy

class BacktestRunner(ABC):
    @abstractmethod
    def run_backtest(self, strategy: Strategy, historical_data, config) -> dict:
        pass
        
    @abstractmethod
    def validate_results(self, backtest_results: dict) -> bool:
        pass