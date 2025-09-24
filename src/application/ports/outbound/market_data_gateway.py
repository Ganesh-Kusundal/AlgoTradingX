#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Market Data Gateway Port

BarsPort, TicksPort, SymbolsPort
"""

from abc import ABC, abstractmethod
from typing import List, AsyncIterator
from src.domains.market_data.models.bar import Bar
from src.domains.market_data.models.tick import Tick
from src.shared.value_objects.identifiers import SymbolId

class MarketDataGateway(ABC):
    @abstractmethod
    def get_bars(self, symbol_id: SymbolId, window) -> List[Bar]:
        pass
        
    @abstractmethod
    async def subscribe_ticks(self, symbols: list) -> AsyncIterator[Tick]:
        pass
        
    @abstractmethod
    def get_symbol(self, symbol_id: SymbolId):
        pass