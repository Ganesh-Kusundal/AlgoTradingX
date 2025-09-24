#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
P&L Calculator Service

Real-time + realized P&L with interest
"""

from src.shared.value_objects.money import Money

class PnLCalculator:
    def calculate_realized_pnl(self, position):
        """
        Calculate realized P&L for a position
        """
        return position.realized_pnl
        
    def calculate_unrealized_pnl(self, position, current_price):
        """
        Calculate unrealized P&L for a position
        """
        if position.quantity.value == 0:
            return Money.zero()
        market_value = position.quantity.value * current_price.value
        cost_basis = position.quantity.value * position.average_price.value
        return Money(amount=market_value - cost_basis)
        
    def calculate_total_pnl(self, portfolio, current_prices):
        """
        Calculate total P&L for portfolio
        """
        realized = sum((pos.realized_pnl for pos in portfolio.positions.values()), Money.zero())
        unrealized = sum(
            (self.calculate_unrealized_pnl(pos, current_prices.get(pos.symbol_id, pos.average_price)) 
             for pos in portfolio.positions.values()),
            Money.zero()
        )
        return realized + unrealized