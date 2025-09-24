#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Trading Gateway Port

OrdersPort, FillsPort, PositionsPort
"""

from abc import ABC, abstractmethod
from typing import AsyncIterator, List
from src.shared.value_objects.order_draft import OrderDraft
from src.shared.value_objects.identifiers import OrderId
from src.domains.trading.models.fill import Fill
from src.domains.portfolio.models.position import Position

class TradingGateway(ABC):
    @abstractmethod
    def place_order(self, order_draft: OrderDraft) -> OrderId:
        pass
        
    @abstractmethod
    def cancel_order(self, order_id: OrderId) -> bool:
        pass
        
    @abstractmethod
    async def subscribe_fills(self) -> AsyncIterator[Fill]:
        pass
        
    @abstractmethod
    def get_positions(self) -> List[Position]:
        pass