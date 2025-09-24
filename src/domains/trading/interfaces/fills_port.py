#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Fills Port Interface

Subscribe to fills/executions only
"""

from abc import ABC, abstractmethod
from typing import AsyncIterator
from src.shared.value_objects.identifiers import OrderId
from src.domains.trading.models.fill import Fill

class FillsPort(ABC):
    @abstractmethod
    async def subscribe_fills(self) -> AsyncIterator[Fill]:
        pass
        
    @abstractmethod
    def get_fills_for_order(self, order_id: OrderId) -> list:
        pass