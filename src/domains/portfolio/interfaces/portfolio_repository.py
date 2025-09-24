#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Portfolio Repository Interface

Portfolio state persistence
"""

from abc import ABC, abstractmethod
from src.shared.value_objects.identifiers import PortfolioId
from src.domains.portfolio.models.portfolio import Portfolio

class PortfolioRepository(ABC):
    @abstractmethod
    def save(self, portfolio: Portfolio) -> None:
        pass
        
    @abstractmethod
    def get(self, portfolio_id: PortfolioId) -> Portfolio:
        pass
        
    @abstractmethod
    def delete(self, portfolio_id: PortfolioId) -> None:
        pass