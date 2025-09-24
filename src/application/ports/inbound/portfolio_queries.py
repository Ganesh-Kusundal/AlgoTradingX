#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Portfolio Queries Port

Portfolio, positions, performance queries
"""

from abc import ABC, abstractmethod
from src.domains.portfolio.models.portfolio import Portfolio

class PortfolioQueries(ABC):
    @abstractmethod
    def get_portfolio(self, portfolio_id) -> Portfolio:
        pass
        
    @abstractmethod
    def get_positions(self, portfolio_id) -> list:
        pass
        
    @abstractmethod
    def get_performance(self, portfolio_id) -> dict:
        pass