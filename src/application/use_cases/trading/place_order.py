#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Place Order Use Case
"""

from src.domains.risk.models.risk_decision import RiskDecision

class RiskRejectionError(Exception):
    def __init__(self, risk_decision: RiskDecision):
        self.risk_decision = risk_decision
        super().__init__(f"Order rejected by risk management: {risk_decision.rejection_reason}")

class PlaceOrder:
    def __init__(self, risk_guard, orders_port):
        self.risk_guard = risk_guard
        self.orders_port = orders_port
        
    def execute(self, order_draft, current_portfolio):
        """
        Place order after risk authorization
        """
        decision = self.risk_guard.authorize(order_draft, current_portfolio)
        if not decision.is_approved:
            raise RiskRejectionError(decision)
        return self.orders_port.place(order_draft)