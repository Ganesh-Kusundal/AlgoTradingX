#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Calculate P&L Use Case
"""

class CalculatePnL:
    def __init__(self, pnl_calculator):
        self.pnl_calculator = pnl_calculator
        
    def execute(self, portfolio, current_prices):
        """
        Calculate total P&L for portfolio
        """
        return self.pnl_calculator.calculate_total_pnl(portfolio, current_prices)