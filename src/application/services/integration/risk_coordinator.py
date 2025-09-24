#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Risk Coordinator Service

Risk calculation + monitoring coordination
"""

class RiskCoordinator:
    def __init__(self, risk_guard, risk_metrics):
        self.risk_guard = risk_guard
        self.risk_metrics = risk_metrics
        
    def authorize_order(self, order_draft, portfolio):
        """
        Authorize order through risk guard
        """
        return self.risk_guard.authorize(order_draft, portfolio)
        
    def calculate_var(self, portfolio):
        """
        Calculate Value at Risk
        """
        return self.risk_metrics.calculate_var(portfolio)
        
    def monitor_exposure(self, portfolio):
        """
        Monitor portfolio exposure
        """
        return self.risk_metrics.calculate_exposure(portfolio)