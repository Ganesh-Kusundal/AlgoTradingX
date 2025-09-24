#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Orders Adapter

OrdersPort impl for Dhan/simulated
"""

from src.domains.trading.interfaces.orders_port import OrdersPort
from src.shared.value_objects.order_draft import OrderDraft
from src.shared.value_objects.identifiers import OrderId
import uuid

class OrdersAdapter(OrdersPort):
    def __init__(self, broker_api=None):
        self.broker_api = broker_api
        self.simulated_orders = {}
        
    def place(self, order_draft: OrderDraft) -> OrderId:
        """
        Place order through broker or simulate
        """
        if self.broker_api:
            # Place real order
            broker_order_id = self.broker_api.place_order(order_draft)
            order_id = OrderId(uuid.uuid4())
            self.simulated_orders[order_id] = broker_order_id
            return order_id
        else:
            # Simulate order placement
            order_id = OrderId(uuid.uuid4())
            self.simulated_orders[order_id] = {
                "status": "placed",
                "order_draft": order_draft
            }
            return order_id
        
    def cancel(self, order_id: OrderId) -> bool:
        """
        Cancel order
        """
        if self.broker_api and order_id in self.simulated_orders:
            broker_order_id = self.simulated_orders[order_id]
            return self.broker_api.cancel_order(broker_order_id)
        elif order_id in self.simulated_orders:
            self.simulated_orders[order_id]["status"] = "cancelled"
            return True
        return False
        
    def replace(self, order_id: OrderId, new_order_draft: OrderDraft) -> OrderId:
        """
        Replace order
        """
        self.cancel(order_id)
        return self.place(new_order_draft)