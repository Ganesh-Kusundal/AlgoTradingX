#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Risk Config Port Interface

Risk limit configuration + updates
"""

from abc import ABC, abstractmethod
from src.domains.risk.models.risk_profile import RiskProfile

class RiskConfigPort(ABC):
    @abstractmethod
    def get_risk_profile(self, profile_id) -> RiskProfile:
        pass
        
    @abstractmethod
    def update_risk_profile(self, risk_profile: RiskProfile) -> None:
        pass
        
    @abstractmethod
    def create_risk_profile(self, risk_profile: RiskProfile) -> None:
        pass