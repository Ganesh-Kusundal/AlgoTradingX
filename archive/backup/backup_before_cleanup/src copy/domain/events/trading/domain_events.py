#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Domain events implementation for the trading system."""

from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional
from abc import ABC
import uuid
import logging
from .financial import Money, Position

logger = logging.getLogger(__name__)

class DomainEvent(ABC):
    """Base class for all domain events."""
    def __init__(self):
        self.id = str(uuid.uuid4())
        self.timestamp = datetime.now()
        self.version = 1

@dataclass
class MarketDataEvent(DomainEvent):
    """Event representing a market data update."""
    symbol: str
    timestamp: datetime
    open_price: Money
    high_price: Money
    low_price: Money
    close_price: Money
    volume: int

@dataclass
class OrderCreatedEvent(DomainEvent):
    """Event representing a new order creation."""
    order_id: str
    symbol: str
    quantity: int
    order_type: str  # 'MARKET', 'LIMIT'
    side: str  # 'BUY', 'SELL'
    price: Optional[Money] = None  # Required for LIMIT orders

@dataclass
class OrderFilledEvent(DomainEvent):
    """Event representing an order fill."""
    order_id: str
    symbol: str
    quantity: int
    fill_price: Money
    timestamp: datetime
    commission: Money

@dataclass
class PositionChangedEvent(DomainEvent):
    """Event representing a position change."""
    symbol: str
    old_position: Position
    new_position: Position
    change_reason: str  # 'TRADE', 'ADJUSTMENT'

@dataclass
class RiskLimitBreachedEvent(DomainEvent):
    """Event representing a risk limit breach."""
    limit_type: str  # 'POSITION_SIZE', 'DRAWDOWN', 'VAR'
    symbol: str
    current_value: float
    limit_value: float
    action_taken: str

class DomainEventPublisher:
    """
    Handles publishing and subscribing to domain events.
    Implements the observer pattern for event handling.
    """
    def __init__(self):
        self._handlers = {}
        self._global_handlers = []
        
    def subscribe(self, event_type: type, handler: callable) -> None:
        """
        Subscribe to specific event type.
        
        Args:
            event_type: Type of event to subscribe to
            handler: Callable to handle the event
        """
        if event_type not in self._handlers:
            self._handlers[event_type] = []
        self._handlers[event_type].append(handler)
        
    def subscribe_all(self, handler: callable) -> None:
        """Subscribe to all events."""
        self._global_handlers.append(handler)
        
    def publish(self, event: DomainEvent) -> None:
        """
        Publish an event to all subscribers.
        
        Args:
            event: Event instance to publish
        """
        event_type = type(event)
        
        # Call specific handlers
        if event_type in self._handlers:
            for handler in self._handlers[event_type]:
                try:
                    handler(event)
                except Exception as e:
                    logger.error(f"Error in event handler: {str(e)}")
        
        # Call global handlers
        for handler in self._global_handlers:
            try:
                handler(event)
            except Exception as e:
                logger.error(f"Error in global event handler: {str(e)}")

# DEPRECATED: Global event publisher replaced with RegistryManager
# Use src.infrastructure.adapters.registry_manager.RegistryManager instead

import warnings

# Create default instance for backward compatibility
event_publisher = DomainEventPublisher()

def get_event_publisher() -> DomainEventPublisher:
    """DEPRECATED: Use RegistryManager instead."""
    warnings.warn(
        "Global event publisher is deprecated. Use RegistryManager with dependency injection.",
        DeprecationWarning,
        stacklevel=2
    )
    return event_publisher

class EventSourced:
    """Mixin for objects that are event sourced."""
    def __init__(self):
        self._version = 0
        self._events = []
        
    def apply_event(self, event: DomainEvent) -> None:
        """
        Apply an event to the entity and store it.
        
        Args:
            event: Event to apply
        """
        self._handle_event(event)
        self._events.append(event)
        self._version += 1
        event_publisher.publish(event)
        
    def _handle_event(self, event: DomainEvent) -> None:
        """
        Handle an event application.
        Must be implemented by subclasses.
        """
        raise NotImplementedError

    @property
    def version(self) -> int:
        """Get current version of the entity."""
        return self._version

    @property
    def events(self) -> List[DomainEvent]:
        """Get all events applied to this entity."""
        return self._events.copy()

def event_handler(event_type: type):
    """
    Decorator for event handlers.
    
    Args:
        event_type: Type of event to handle
    """
    def decorator(handler):
        event_publisher.subscribe(event_type, handler)
        return handler
    return decorator