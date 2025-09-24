#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Account Gateway Interface

Cash/margin from broker
"""

from abc import ABC, abstractmethod
from src.shared.value_objects.identifiers import AccountId
from src.shared.value_objects.money import Money

class AccountGateway(ABC):
    @abstractmethod
    def get_cash_balance(self, account_id: AccountId) -> Money:
        pass
        
    @abstractmethod
    def get_margin_balance(self, account_id: AccountId) -> Money:
        pass
        
    @abstractmethod
    def get_margin_used(self, account_id: AccountId) -> Money:
        pass