#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Strategy Domain Events

SignalGenerated, StrategyStarted, etc.
"""

from dataclasses import dataclass
from datetime import datetime
from src.shared.value_objects.identifiers import StrategyId, SignalId

@dataclass
class DomainEvent:
    event_id: str
    occurred_at: datetime

@dataclass
class SignalGenerated(DomainEvent):
    signal_details: dict

@dataclass
class StrategyStarted(DomainEvent):
    strategy_id: StrategyId
    start_time: datetime

@dataclass
class StrategyPaused(DomainEvent):
    strategy_id: StrategyId
    pause_reason: str

@dataclass
class SignalBudgetExceeded(DomainEvent):
    strategy_id: StrategyId
    current_count: int
    limit: int