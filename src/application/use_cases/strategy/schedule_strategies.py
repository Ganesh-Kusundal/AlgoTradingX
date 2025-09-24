#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Schedule Strategies Use Case
"""

class ScheduleStrategies:
    def __init__(self, strategy_scheduler):
        self.strategy_scheduler = strategy_scheduler
        
    def start_strategy(self, strategy):
        """
        Start strategy execution
        """
        self.strategy_scheduler.start_strategy(strategy)
        
    def stop_strategy(self, strategy):
        """
        Stop strategy execution
        """
        self.strategy_scheduler.stop_strategy(strategy)
        
    def enforce_cutoff(self, strategy, current_time):
        """
        Enforce strategy cutoff rules
        """
        self.strategy_scheduler.enforce_cutoff(strategy, current_time)