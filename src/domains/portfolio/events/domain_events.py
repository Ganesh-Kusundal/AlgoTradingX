#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Portfolio Domain Events

PositionOpened, PositionClosed, etc.
"""

from dataclasses import dataclass
from datetime import datetime
from src.shared.value_objects.identifiers import SymbolId, PortfolioId
from src.domains.portfolio.models.position import Position
from src.shared.value_objects.money import Money

@dataclass
class DomainEvent:
    event_id: str
    occurred_at: datetime

@dataclass
class PositionOpened(DomainEvent):
    portfolio_id: PortfolioId
    symbol_id: SymbolId
    initial_fill: dict

@dataclass
class PositionIncreased(DomainEvent):
    portfolio_id: PortfolioId
    symbol_id: SymbolId
    fill_details: dict

@dataclass
class PositionReduced(DomainEvent):
    portfolio_id: PortfolioId
    symbol_id: SymbolId
    fill_details: dict
    realized_pnl: Money

@dataclass
class PositionClosed(DomainEvent):
    portfolio_id: PortfolioId
    symbol_id: SymbolId
    final_fill: dict
    total_realized_pnl: Money