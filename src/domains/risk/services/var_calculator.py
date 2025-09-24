#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VaR Calculator Service

VaR models with backtesting validation
"""

from src.domains.risk.models.var_calculation import VaRCalculation

class VaRCalculator:
    def calculate_var(self, portfolio, method="historical") -> VaRCalculation:
        """
        Calculate Value at Risk
        """
        var_calc = VaRCalculation(method=method)
        # Implementation here
        return var_calc
        
    def backtest_var(self, var_model, historical_data):
        """
        Backtest VaR model with historical data
        """
        # Implementation here
        pass