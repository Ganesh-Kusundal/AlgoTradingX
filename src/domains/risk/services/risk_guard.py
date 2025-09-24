#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Risk Guard Service

RiskGuard - authoritative order approval
"""

from src.domains.risk.models.risk_decision import RiskDecision
from src.domains.risk.models.risk_profile import RiskProfile

class RiskGuard:
    def __init__(self, risk_profile: RiskProfile):
        self.risk_profile = risk_profile
        
    def authorize(self, order_draft, current_portfolio) -> RiskDecision:
        """
        Authoritative pre-trade risk check
        """
        return self.risk_profile.authorize_order(order_draft, current_portfolio)