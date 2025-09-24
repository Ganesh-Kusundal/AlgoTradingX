#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Market Data Coordinator Service

DuckDB + live stream coordination
"""

class MarketDataCoordinator:
    def __init__(self, bars_port, ticks_port):
        self.bars_port = bars_port
        self.ticks_port = ticks_port
        
    def get_historical_data(self, symbol, window):
        """
        Get historical bar data
        """
        return self.bars_port.get_bars(symbol, window)
        
    async def subscribe_live_data(self, symbols):
        """
        Subscribe to live tick data
        """
        async for tick in self.ticks_port.subscribe_ticks(symbols):
            yield tick