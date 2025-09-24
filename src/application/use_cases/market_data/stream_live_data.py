#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Stream Live Data Use Case
"""

class StreamLiveData:
    def __init__(self, market_data_gateway):
        self.market_data_gateway = market_data_gateway
        
    async def stream_ticks(self, symbols):
        """
        Stream live tick data for symbols
        """
        async for tick in self.market_data_gateway.subscribe_ticks(symbols):
            yield tick