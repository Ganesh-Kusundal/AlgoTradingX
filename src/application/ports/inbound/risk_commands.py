#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Risk Commands Port

UpdateLimits, AssessRisk commands
"""

from abc import ABC, abstractmethod
from src.domains.risk.models.risk_profile import RiskProfile

class RiskCommands(ABC):
    @abstractmethod
    def update_limits(self, risk_profile: RiskProfile) -> bool:
        pass
        
    @abstractmethod
    def assess_risk(self, portfolio) -> dict:
        pass