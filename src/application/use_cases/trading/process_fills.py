#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Process Fills Use Case
"""

class ProcessFills:
    def __init__(self, fills_port, portfolio):
        self.fills_port = fills_port
        self.portfolio = portfolio
        
    def process_fill(self, fill, side):
        """
        Process fill and update portfolio
        """
        self.portfolio.apply_fill(fill, side)
        
    def get_fills_for_order(self, order_id):
        """
        Get all fills for an order
        """
        return self.fills_port.get_fills_for_order(order_id)