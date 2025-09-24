#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Run Strategy Live Use Case
"""

class RunStrategyLive:
    def __init__(self, strategy_orchestrator):
        self.strategy_orchestrator = strategy_orchestrator
        
    def execute(self, strategy, market_data):
        """
        Run strategy in live mode
        """
        return self.strategy_orchestrator.execute_strategy(strategy, market_data)