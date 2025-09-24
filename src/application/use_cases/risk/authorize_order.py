#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Authorize Order Use Case
"""

from src.domains.risk.models.risk_decision import RiskDecision

class AuthorizeOrder:
    def __init__(self, risk_guard):
        self.risk_guard = risk_guard
        
    def execute(self, order_draft, current_portfolio) -> RiskDecision:
        """
        Authorize order through risk guard
        """
        return self.risk_guard.authorize(order_draft, current_portfolio)