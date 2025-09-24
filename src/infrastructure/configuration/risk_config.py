#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Risk Configuration

Risk limits configuration
"""

from src.domains.risk.models.risk_limits import GlobalRiskLimit
from src.shared.value_objects.money import Money

class RiskConfig:
    def __init__(self):
        self.global_limits = GlobalRiskLimit(
            max_daily_loss=Money(amount=10000),
            max_orders_per_minute=10,
            max_gross_exposure=Money(amount=500000),
            max_net_exposure=Money(amount=100000)
        )
        self.default_strategy_limits = {
            "max_position_size": 100000,
            "max_leverage": 1.0,
            "risk_per_trade": 0.01
        }
        
    def get_global_limits(self):
        """
        Get global risk limits
        """
        return self.global_limits
        
    def get_strategy_limits(self, strategy_type="default"):
        """
        Get strategy-specific limits
        """
        return self.default_strategy_limits