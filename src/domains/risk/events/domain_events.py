#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Risk Domain Events

RiskLimitBreached, CircuitBreakerTriggered
"""

from dataclasses import dataclass
from datetime import datetime
from src.shared.value_objects.money import Money

@dataclass
class DomainEvent:
    event_id: str
    occurred_at: datetime

@dataclass
class RiskLimitBreached(DomainEvent):
    limit_type: str
    current_value: Money
    limit_value: Money

@dataclass
class CircuitBreakerTriggered(DomainEvent):
    breaker_type: str
    trigger_reason: str

@dataclass
class OrderRejected(DomainEvent):
    order_id: str
    risk_decision: dict