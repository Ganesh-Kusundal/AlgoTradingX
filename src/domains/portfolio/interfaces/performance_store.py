#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Performance Store Interface

Historical performance data
"""

from abc import ABC, abstractmethod
from src.shared.value_objects.identifiers import PortfolioId
from src.domains.portfolio.models.performance import Performance

class PerformanceStore(ABC):
    @abstractmethod
    def save_performance(self, portfolio_id: PortfolioId, performance: Performance) -> None:
        pass
        
    @abstractmethod
    def get_performance_history(self, portfolio_id: PortfolioId) -> list:
        pass