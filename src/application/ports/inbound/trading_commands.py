#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Trading Commands Port

PlaceOrder, CancelOrder commands
"""

from abc import ABC, abstractmethod
from src.shared.value_objects.order_draft import OrderDraft
from src.shared.value_objects.identifiers import OrderId

class TradingCommands(ABC):
    @abstractmethod
    def place_order(self, order_draft: OrderDraft) -> OrderId:
        pass
        
    @abstractmethod
    def cancel_order(self, order_id: OrderId) -> bool:
        pass