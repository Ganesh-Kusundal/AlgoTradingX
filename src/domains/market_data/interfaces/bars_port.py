#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Bars Port Interface

Windowed bars fetch + streaming
"""

from abc import ABC, abstractmethod
from typing import List
from src.shared.value_objects.identifiers import SymbolId
from src.domains.market_data.models.bar import Bar

class BarsPort(ABC):
    @abstractmethod
    def get_bars(self, symbol_id: SymbolId, window) -> List[Bar]:
        pass
        
    @abstractmethod
    def stream_bars(self, symbol_id: SymbolId):
        pass