#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Risk Guard Port Interface

authorize(OrderDraft) -> RiskDecision
"""

from abc import ABC, abstractmethod
from src.shared.value_objects.order_draft import OrderDraft
from src.domains.risk.models.risk_decision import RiskDecision
from src.domains.portfolio.models.portfolio import Portfolio

class RiskGuardPort(ABC):
    @abstractmethod
    def authorize(self, order_draft: OrderDraft, current_portfolio: Portfolio) -> RiskDecision:
        pass