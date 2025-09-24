#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Risk Gateway Port

RiskGuardPort, RiskMetricsPort
"""

from abc import ABC, abstractmethod
from src.domains.risk.models.risk_decision import RiskDecision
from src.domains.risk.models.var_calculation import VaRCalculation
from src.domains.risk.models.exposure_calculation import ExposureCalculation
from src.shared.value_objects.order_draft import OrderDraft
from src.domains.portfolio.models.portfolio import Portfolio

class RiskGateway(ABC):
    @abstractmethod
    def authorize(self, order_draft: OrderDraft, portfolio: Portfolio) -> RiskDecision:
        pass
        
    @abstractmethod
    def calculate_var(self, portfolio) -> VaRCalculation:
        pass
        
    @abstractmethod
    def calculate_exposure(self, portfolio) -> ExposureCalculation:
        pass