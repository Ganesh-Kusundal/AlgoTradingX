#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Portfolio Orchestrator Service

Fill → Position → Risk update flow
"""

class PortfolioOrchestrator:
    def __init__(self, portfolio, risk_guard):
        self.portfolio = portfolio
        self.risk_guard = risk_guard
        
    def process_fill(self, fill, side):
        """
        Process fill and update portfolio
        """
        self.portfolio.apply_fill(fill, side)
        
    def validate_risk_after_update(self, order_draft):
        """
        Validate risk after portfolio update
        """
        return self.risk_guard.authorize(order_draft, self.portfolio)