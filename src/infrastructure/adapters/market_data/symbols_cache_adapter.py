#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Symbols Cache Adapter

SymbolsPort impl with NSE reference
"""

from src.domains.market_data.interfaces.symbols_port import SymbolsPort
from src.domains.market_data.models.symbol import Symbol

class SymbolsCacheAdapter(SymbolsPort):
    def __init__(self):
        self.symbols_cache = {}
        
    def get_symbol(self, symbol_id):
        """
        Get symbol from cache
        """
        return self.symbols_cache.get(symbol_id)
        
    def get_all_symbols(self):
        """
        Get all symbols
        """
        return list(self.symbols_cache.values())
        
    def is_trading_active(self, symbol_id):
        """
        Check if symbol is actively trading
        """
        symbol = self.symbols_cache.get(symbol_id)
        if symbol:
            return symbol.trading_status == "ACTIVE"
        return False
        
    def update_symbol(self, symbol: Symbol):
        """
        Update symbol in cache
        """
        self.symbols_cache[symbol.symbol_id] = symbol