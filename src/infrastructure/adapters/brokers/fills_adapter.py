#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Fills Adapter

FillsPort impl with idempotency
"""

from src.domains.trading.interfaces.fills_port import FillsPort
from src.domains.trading.models.fill import Fill
import asyncio

class FillsAdapter(FillsPort):
    def __init__(self, broker_api=None):
        self.broker_api = broker_api
        self.processed_fills = set()
        
    async def subscribe_fills(self):
        """
        Subscribe to fills from broker with idempotency
        """
        if self.broker_api:
            async for fill_data in self.broker_api.stream_fills():
                # Check if fill already processed
                fill_key = f"{fill_data['execution_id']}"
                if fill_key not in self.processed_fills:
                    self.processed_fills.add(fill_key)
                    fill = Fill(**fill_data)
                    yield fill
        else:
            # Simulate fills
            # Implementation here
            pass
            
    def get_fills_for_order(self, order_id):
        """
        Get fills for specific order
        """
        if self.broker_api:
            return self.broker_api.get_fills_for_order(order_id)
        else:
            # Return simulated fills
            return []