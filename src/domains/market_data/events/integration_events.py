#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Market Data Integration Events

Versioned cross-domain events (v1.*)
"""

from dataclasses import dataclass
from datetime import datetime
from src.shared.events.event_envelope import EventEnvelope

@dataclass
class IntegrationEvent(EventEnvelope):
    pass

@dataclass
class BarReceivedV1(IntegrationEvent):
    event_type: str = "v1.market_data.bar.received"

@dataclass
class TradingSessionStartedV1(IntegrationEvent):
    event_type: str = "v1.market_data.session.started"