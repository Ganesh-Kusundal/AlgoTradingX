#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Market Data Domain Events

Lightweight intra-domain events
"""

from dataclasses import dataclass
from datetime import datetime
from src.shared.value_objects.identifiers import SymbolId
from src.domains.market_data.models.bar import Bar
from src.domains.market_data.models.tick import Tick

@dataclass
class DomainEvent:
    event_id: str
    occurred_at: datetime

@dataclass
class BarReceived(DomainEvent):
    symbol_id: SymbolId
    bar_data: Bar

@dataclass
class TickReceived(DomainEvent):
    symbol_id: SymbolId
    tick_data: Tick

@dataclass
class TradingSessionStarted(DomainEvent):
    date: datetime
    session_type: str