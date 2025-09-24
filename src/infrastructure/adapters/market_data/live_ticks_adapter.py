#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Live Ticks Adapter

TicksPort impl with backpressure
"""

from src.domains.market_data.interfaces.ticks_port import TicksPort
import asyncio

class LiveTicksAdapter(TicksPort):
    def __init__(self, data_feed):
        self.data_feed = data_feed
        
    async def subscribe_ticks(self, symbols):
        """
        Subscribe to live tick data with backpressure handling
        """
        async for tick in self.data_feed.stream_ticks(symbols):
            yield tick