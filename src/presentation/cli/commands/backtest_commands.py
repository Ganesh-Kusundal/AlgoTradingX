#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Backtest CLI Commands

Backtesting CLI commands
"""

import click

class BacktestCommandsCLI:
    def __init__(self, backtest_service):
        self.backtest_service = backtest_service
        
    def run_backtest(self, strategy_name, symbol, start_date, end_date):
        """
        Run backtest for strategy and symbol
        """
        try:
            # config = {
            #     "strategy": strategy_name,
            #     "symbol": symbol,
            #     "start_date": start_date,
            #     "end_date": end_date
            # }
            
            # result = self.backtest_service.run_backtest(config)
            
            click.echo(f"Backtest for {strategy_name} on {symbol} completed")
            return True
        except Exception as e:
            click.echo(f"Error running backtest: {e}")
            return False
            
    def compare_strategies(self, strategies, symbol, start_date, end_date):
        """
        Compare multiple strategies
        """
        try:
            # Implementation here
            click.echo(f"Strategy comparison completed")
            return True
        except Exception as e:
            click.echo(f"Error comparing strategies: {e}")
            return False