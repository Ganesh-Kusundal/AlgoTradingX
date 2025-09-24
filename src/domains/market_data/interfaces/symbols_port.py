#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Symbols Port Interface

Reference data + trading status
"""

from abc import ABC, abstractmethod
from src.shared.value_objects.identifiers import SymbolId
from src.domains.market_data.models.symbol import Symbol

class SymbolsPort(ABC):
    @abstractmethod
    def get_symbol(self, symbol_id: SymbolId) -> Symbol:
        pass
        
    @abstractmethod
    def get_all_symbols(self) -> list:
        pass
        
    @abstractmethod
    def is_trading_active(self, symbol_id: SymbolId) -> bool:
        pass