#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Cancel Order Use Case
"""

class CancelOrder:
    def __init__(self, orders_port):
        self.orders_port = orders_port
        
    def execute(self, order_id):
        """
        Cancel order by ID
        """
        return self.orders_port.cancel(order_id)