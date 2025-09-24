#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Backtest Presenter

Backtest result presentation
"""

import json
from tabulate import tabulate
import matplotlib.pyplot as plt

class BacktestPresenter:
    def __init__(self):
        pass
        
    def present_backtest_results(self, results):
        """
        Present backtest results
        """
        print("Backtest Results:")
        print(f"  Total Return: {results.get('total_return', 0):.2f}%")
        print(f"  Sharpe Ratio: {results.get('sharpe_ratio', 0):.2f}")
        print(f"  Max Drawdown: {results.get('max_drawdown', 0):.2f}%")
        print(f"  Win Rate: {results.get('win_rate', 0):.2f}%")
        print(f"  Number of Trades: {results.get('num_trades', 0)}")
        
    def present_trade_log(self, trades):
        """
        Present trade log
        """
        if not trades:
            print("No trades executed")
            return
            
        table_data = []
        for trade in trades:
            table_data.append([
                trade.get('timestamp', ''),
                trade.get('symbol', ''),
                trade.get('side', ''),
                trade.get('quantity', 0),
                trade.get('price', 0),
                trade.get('pnl', 0)
            ])
            
        print(tabulate(table_data, 
                      headers=["Time", "Symbol", "Side", "Quantity", "Price", "P&L"],
                      tablefmt="grid"))
                      
    def plot_equity_curve(self, equity_curve):
        """
        Plot equity curve
        """
        plt.figure(figsize=(12, 6))
        plt.plot(equity_curve)
        plt.title("Equity Curve")
        plt.xlabel("Time")
        plt.ylabel("Portfolio Value")
        plt.grid(True)
        plt.show()