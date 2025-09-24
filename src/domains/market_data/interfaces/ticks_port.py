#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Ticks Port Interface

Live stream with backpressure
"""

from abc import ABC, abstractmethod
from typing import AsyncIterator
from src.shared.value_objects.identifiers import SymbolId
from src.domains.market_data.models.tick import Tick

class TicksPort(ABC):
    @abstractmethod
    async def subscribe_ticks(self, symbols: list) -> AsyncIterator[Tick]:
        pass