#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Positions Port Interface

Read-only position queries only
"""

from abc import ABC, abstractmethod
from typing import List
from src.shared.value_objects.identifiers import SymbolId
from src.domains.portfolio.models.position import Position

class PositionsPort(ABC):
    @abstractmethod
    def get_positions(self) -> List[Position]:
        pass
        
    @abstractmethod
    def get_position_for_symbol(self, symbol_id: SymbolId) -> Position:
        pass