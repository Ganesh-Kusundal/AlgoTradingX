#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Risk Integration Events

v1.risk.order.rejected, etc.
"""

from dataclasses import dataclass
from src.shared.events.event_envelope import EventEnvelope

@dataclass
class IntegrationEvent(EventEnvelope):
    pass

@dataclass
class OrderRejectedV1(IntegrationEvent):
    event_type: str = "v1.risk.order.rejected"

@dataclass
class LimitBreachedV1(IntegrationEvent):
    event_type: str = "v1.risk.limit.breached"

@dataclass
class CircuitBreakerTriggeredV1(IntegrationEvent):
    event_type: str = "v1.risk.circuit_breaker.triggered"