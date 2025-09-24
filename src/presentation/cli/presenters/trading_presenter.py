#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Trading Presenter

Trading result presentation
"""

import json
from tabulate import tabulate

class TradingPresenter:
    def __init__(self):
        pass
        
    def present_order_confirmation(self, order_id, order_details):
        """
        Present order confirmation
        """
        print(f"Order Confirmation:")
        print(f"  Order ID: {order_id}")
        print(f"  Details: {json.dumps(order_details, indent=2)}")
        
    def present_order_status(self, order_id, status, fills=None):
        """
        Present order status
        """
        print(f"Order Status:")
        print(f"  Order ID: {order_id}")
        print(f"  Status: {status}")
        
        if fills:
            print(f"  Fills:")
            for fill in fills:
                print(f"    {json.dumps(fill, indent=2)}")
                
    def present_positions(self, positions):
        """
        Present portfolio positions
        """
        if not positions:
            print("No open positions")
            return
            
        table_data = []
        for position in positions:
            table_data.append([
                position.symbol_id,
                position.quantity.value,
                position.average_price.value,
                position.realized_pnl.amount
            ])
            
        print(tabulate(table_data, 
                      headers=["Symbol", "Quantity", "Avg Price", "P&L"],
                      tablefmt="grid"))