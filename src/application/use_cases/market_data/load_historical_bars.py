#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Load Historical Bars Use Case
"""

class LoadHistoricalBars:
    def __init__(self, market_data_gateway):
        self.market_data_gateway = market_data_gateway
        
    def load_bars(self, symbol, date_range):
        """
        Load historical bars for symbol within date range
        """
        return self.market_data_gateway.get_bars(symbol, date_range)