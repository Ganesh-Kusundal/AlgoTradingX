#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Orders Port Interface

Place/cancel/replace orders only
"""

from abc import ABC, abstractmethod
from src.shared.value_objects.identifiers import OrderId
from src.shared.value_objects.order_draft import OrderDraft

class OrdersPort(ABC):
    @abstractmethod
    def place(self, order_draft: OrderDraft) -> OrderId:
        pass
        
    @abstractmethod
    def cancel(self, order_id: OrderId) -> bool:
        pass
        
    @abstractmethod
    def replace(self, order_id: OrderId, new_order_draft: OrderDraft) -> OrderId:
        pass