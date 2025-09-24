#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Portfolio Validator Service

Enforce exposure + concentration limits
"""

from src.shared.value_objects.money import Money

class PortfolioValidator:
    def validate_exposure_limit(self, portfolio, limit: Money) -> bool:
        """
        Validate portfolio exposure limit
        """
        return portfolio.total_exposure() <= limit
        
    def validate_concentration_limit(self, portfolio, symbol_id, limit: Money) -> bool:
        """
        Validate position concentration limit for a specific symbol
        """
        if symbol_id in portfolio.positions:
            return portfolio.positions[symbol_id].market_value() <= limit
        return True