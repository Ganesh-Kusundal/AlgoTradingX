#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Risk Guard Implementation

RiskGuardPort implementation
"""

from src.domains.risk.interfaces.risk_guard_port import RiskGuardPort
from src.domains.risk.models.risk_decision import RiskDecision
from src.domains.risk.models.risk_profile import RiskProfile

class RiskGuardImpl(RiskGuardPort):
    def __init__(self, risk_profile: RiskProfile):
        self.risk_profile = risk_profile
        
    def authorize(self, order_draft, current_portfolio) -> RiskDecision:
        """
        Authorize order through risk profile
        """
        return self.risk_profile.authorize_order(order_draft, current_portfolio)