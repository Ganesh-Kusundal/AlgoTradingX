#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Trading Domain Events

OrderPlaced, OrderFilled, etc.
"""

from dataclasses import dataclass
from datetime import datetime
from src.shared.value_objects.identifiers import OrderId, SymbolId
from src.domains.trading.models.order import Order
from src.domains.trading.models.fill import Fill

@dataclass
class DomainEvent:
    event_id: str
    occurred_at: datetime

@dataclass
class OrderCreated(DomainEvent):
    order_id: OrderId
    order_details: Order

@dataclass
class OrderAcknowledged(DomainEvent):
    order_id: OrderId
    broker_order_id: str

@dataclass
class OrderPartiallyFilled(DomainEvent):
    order_id: OrderId
    fill_details: Fill

@dataclass
class OrderFilled(DomainEvent):
    order_id: OrderId
    final_fill_details: Fill

@dataclass
class OrderCancelled(DomainEvent):
    order_id: OrderId
    reason: str

@dataclass
class OrderRejected(DomainEvent):
    order_id: OrderId
    rejection_reason: str