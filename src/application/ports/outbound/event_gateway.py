#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Event Gateway Port

EventBus, EventStore, OutboxProcessor
"""

from abc import ABC, abstractmethod
from src.shared.events.event_envelope import EventEnvelope

class EventGateway(ABC):
    @abstractmethod
    def publish_event(self, event: EventEnvelope) -> None:
        pass
        
    @abstractmethod
    def save_event(self, event: EventEnvelope) -> None:
        pass
        
    @abstractmethod
    def get_unpublished_events(self) -> list:
        pass
        
    @abstractmethod
    def mark_event_as_published(self, event_id: str) -> None:
        pass