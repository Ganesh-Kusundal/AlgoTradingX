#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Trading Orchestrator Service

Signal → RiskGuard → OrdersPort flow
"""

class TradingOrchestrator:
    def __init__(self, risk_guard, orders_port):
        self.risk_guard = risk_guard
        self.orders_port = orders_port
        
    def execute_trade(self, signal, portfolio):
        """
        Execute trade from signal through risk approval to order placement
        """
        order_draft = signal.to_order_draft(quantity=signal.context.get('quantity'))
        decision = self.risk_guard.authorize(order_draft, portfolio)
        
        if decision.is_approved:
            return self.orders_port.place(order_draft)
        else:
            # Handle rejection
            return None