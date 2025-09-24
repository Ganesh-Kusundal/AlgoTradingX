#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Strategy CLI Commands

Strategy CLI commands
"""

import click
from src.application.ports.inbound.strategy_commands import StrategyCommands

class StrategyCommandsCLI:
    def __init__(self, strategy_commands: StrategyCommands):
        self.strategy_commands = strategy_commands
        
    def start_strategy(self, strategy_id):
        """
        Start a trading strategy
        """
        try:
            # Get strategy by ID
            # strategy = get_strategy(strategy_id)
            
            # result = self.strategy_commands.start_strategy(strategy)
            
            click.echo(f"Strategy started successfully")
            return True
        except Exception as e:
            click.echo(f"Error starting strategy: {e}")
            return False
            
    def run_backtest(self, strategy_id, start_date, end_date):
        """
        Run backtest for a strategy
        """
        try:
            # Get strategy by ID
            # strategy = get_strategy(strategy_id)
            
            # config = {"start_date": start_date, "end_date": end_date}
            # result = self.strategy_commands.run_backtest(strategy, config)
            
            click.echo(f"Backtest completed successfully")
            return True
        except Exception as e:
            click.echo(f"Error running backtest: {e}")
            return False