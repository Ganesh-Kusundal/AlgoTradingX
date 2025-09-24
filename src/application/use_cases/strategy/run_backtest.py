#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Run Backtest Use Case
"""

class RunBacktest:
    def __init__(self, backtest_coordinator):
        self.backtest_coordinator = backtest_coordinator
        
    def execute(self, strategy, historical_data, execution_policy):
        """
        Run backtest for strategy
        """
        return self.backtest_coordinator.run_backtest(strategy, historical_data, execution_policy)