#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Risk Metrics Port Interface

VaR/exposure calculations (batch/stream)
"""

from abc import ABC, abstractmethod
from src.domains.risk.models.var_calculation import VaRCalculation
from src.domains.risk.models.exposure_calculation import ExposureCalculation

class RiskMetricsPort(ABC):
    @abstractmethod
    def calculate_var(self, portfolio, method="historical") -> VaRCalculation:
        pass
        
    @abstractmethod
    def calculate_exposure(self, portfolio) -> ExposureCalculation:
        pass