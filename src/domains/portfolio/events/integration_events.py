#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Portfolio Integration Events

v1.portfolio.rebalanced, etc.
"""

from dataclasses import dataclass
from src.shared.events.event_envelope import EventEnvelope

@dataclass
class IntegrationEvent(EventEnvelope):
    pass

@dataclass
class PositionUpdatedV1(IntegrationEvent):
    event_type: str = "v1.portfolio.position.updated"

@dataclass
class PnLCalculatedV1(IntegrationEvent):
    event_type: str = "v1.portfolio.pnl.calculated"