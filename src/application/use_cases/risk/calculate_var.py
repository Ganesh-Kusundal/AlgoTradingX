#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Calculate VaR Use Case
"""

class CalculateVaR:
    def __init__(self, var_calculator):
        self.var_calculator = var_calculator
        
    def execute(self, portfolio, method="historical"):
        """
        Calculate Value at Risk for portfolio
        """
        return self.var_calculator.calculate_var(portfolio, method)