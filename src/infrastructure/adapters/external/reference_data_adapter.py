#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Reference Data Adapter

External reference data
"""

class ReferenceDataAdapter:
    def __init__(self, data_provider=None):
        self.data_provider = data_provider
        self.cache = {}
        
    def get_symbol_details(self, symbol_id):
        """
        Get symbol details from external source
        """
        if symbol_id in self.cache:
            return self.cache[symbol_id]
            
        if self.data_provider:
            details = self.data_provider.get_symbol_details(symbol_id)
            self.cache[symbol_id] = details
            return details
        else:
            # Return simulated data
            return {
                "symbol_id": symbol_id,
                "exchange_symbol": f"SYM{symbol_id}",
                "lot_size": 1,
                "tick_size": 0.05
            }
            
    def get_market_holidays(self):
        """
        Get market holidays from external source
        """
        if "holidays" in self.cache:
            return self.cache["holidays"]
            
        if self.data_provider:
            holidays = self.data_provider.get_market_holidays()
            self.cache["holidays"] = holidays
            return holidays
        else:
            # Return simulated holidays
            return []
            
    def refresh_cache(self):
        """
        Refresh cached reference data
        """
        self.cache.clear()