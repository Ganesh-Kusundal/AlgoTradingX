#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Trading Integration Events

v1.order.fill.reported, etc.
"""

from dataclasses import dataclass
from src.shared.events.event_envelope import EventEnvelope

@dataclass
class IntegrationEvent(EventEnvelope):
    pass

@dataclass
class OrderPlacedV1(IntegrationEvent):
    event_type: str = "v1.order.placed"

@dataclass
class OrderFillReportedV1(IntegrationEvent):
    event_type: str = "v1.order.fill.reported"

@dataclass
class OrderRejectedV1(IntegrationEvent):
    event_type: str = "v1.order.rejected"