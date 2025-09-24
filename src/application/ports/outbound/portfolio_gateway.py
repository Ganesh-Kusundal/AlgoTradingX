#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Portfolio Gateway Port

PortfolioRepository, AccountGateway
"""

from abc import ABC, abstractmethod
from src.domains.portfolio.models.portfolio import Portfolio
from src.domains.portfolio.models.account import Account
from src.shared.value_objects.identifiers import PortfolioId, AccountId

class PortfolioGateway(ABC):
    @abstractmethod
    def save_portfolio(self, portfolio: Portfolio) -> None:
        pass
        
    @abstractmethod
    def get_portfolio(self, portfolio_id: PortfolioId) -> Portfolio:
        pass
        
    @abstractmethod
    def get_account(self, account_id: AccountId) -> Account:
        pass
        
    @abstractmethod
    def update_account(self, account: Account) -> None:
        pass