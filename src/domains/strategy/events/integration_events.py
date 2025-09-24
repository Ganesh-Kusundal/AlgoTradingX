#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Strategy Integration Events

v1.strategy.signal.generated, etc.
"""

from dataclasses import dataclass
from src.shared.events.event_envelope import EventEnvelope

@dataclass
class IntegrationEvent(EventEnvelope):
    pass

@dataclass
class SignalGeneratedV1(IntegrationEvent):
    event_type: str = "v1.strategy.signal.generated"

@dataclass
class StrategyStartedV1(IntegrationEvent):
    event_type: str = "v1.strategy.started"

@dataclass
class BudgetExceededV1(IntegrationEvent):
    event_type: str = "v1.strategy.budget.exceeded"