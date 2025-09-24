#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Broker Coordinator Service

Order/fill/position broker coordination
"""

class BrokerCoordinator:
    def __init__(self, orders_port, fills_port, positions_port):
        self.orders_port = orders_port
        self.fills_port = fills_port
        self.positions_port = positions_port
        
    def place_order(self, order_draft):
        """
        Place order through broker
        """
        return self.orders_port.place(order_draft)
        
    def cancel_order(self, order_id):
        """
        Cancel order through broker
        """
        return self.orders_port.cancel(order_id)
        
    async def monitor_fills(self):
        """
        Monitor fills from broker
        """
        async for fill in self.fills_port.subscribe_fills():
            yield fill
            
    def get_positions(self):
        """
        Get current positions from broker
        """
        return self.positions_port.get_positions()