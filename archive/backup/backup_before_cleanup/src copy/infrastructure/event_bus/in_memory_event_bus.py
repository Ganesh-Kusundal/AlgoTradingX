"""
In-Memory Event Bus Implementation
Event-Driven Architecture with SOLID Principles
"""

import asyncio
from typing import Dict, List, Set, Type
from collections import defaultdict

from src.shared.events.domain_event import DomainEvent, EventHandler, EventBus


class InMemoryEventBus(EventBus):
    """
    In-memory event bus implementation following SOLID principles.
    Implements Event-Driven Architecture pattern.
    """
    
    def __init__(self):
        self._handlers: Dict[Type[DomainEvent], Set[EventHandler]] = defaultdict(set)
        self._event_queue: asyncio.Queue = asyncio.Queue()
        self._is_running = False
        self._processing_task: asyncio.Task = None

    async def start(self) -> None:
        """Start the event bus processing."""
        if not self._is_running:
            self._is_running = True
            self._processing_task = asyncio.create_task(self._process_events())

    async def stop(self) -> None:
        """Stop the event bus processing."""
        self._is_running = False
        if self._processing_task:
            self._processing_task.cancel()
            try:
                await self._processing_task
            except asyncio.CancelledError:
                pass

    async def publish(self, event: DomainEvent) -> None:
        """
        Publish a domain event.
        Follows Open/Closed Principle - can be extended without modification.
        """
        await self._event_queue.put(event)

    async def subscribe(self, handler: EventHandler) -> None:
        """
        Subscribe an event handler.
        Follows Interface Segregation Principle.
        """
        # Register handler for all event types it can handle
        for event_type in self._get_event_types_for_handler(handler):
            self._handlers[event_type].add(handler)

    async def unsubscribe(self, handler: EventHandler) -> None:
        """
        Unsubscribe an event handler.
        """
        for event_type in self._handlers:
            self._handlers[event_type].discard(handler)

    async def _process_events(self) -> None:
        """
        Process events from the queue.
        Implements event-driven processing pattern.
        """
        while self._is_running:
            try:
                # Wait for event with timeout
                event = await asyncio.wait_for(self._event_queue.get(), timeout=1.0)
                await self._handle_event(event)
            except asyncio.TimeoutError:
                continue
            except Exception as e:
                # Log error but continue processing
                print(f"Error processing event: {e}")

    async def _handle_event(self, event: DomainEvent) -> None:
        """
        Handle a single event by calling all registered handlers.
        Follows Single Responsibility Principle.
        """
        event_type = type(event)
        handlers = self._handlers.get(event_type, set())

        # Execute handlers concurrently
        tasks = []
        for handler in handlers:
            if handler.can_handle(event):
                task = asyncio.create_task(self._execute_handler(handler, event))
                tasks.append(task)

        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)

    async def _execute_handler(self, handler: EventHandler, event: DomainEvent) -> None:
        """
        Execute a single event handler with error handling.
        """
        try:
            await handler.handle(event)
        except Exception as e:
            # Log error but don't stop processing
            print(f"Error in handler {handler.__class__.__name__}: {e}")

    def _get_event_types_for_handler(self, handler: EventHandler) -> List[Type[DomainEvent]]:
        """
        Get event types that a handler can handle.
        This is a simplified implementation - in practice, you might use
        annotations or other mechanisms to determine event types.
        """
        # For now, return all event types
        # In a real implementation, you'd inspect the handler's methods
        # or use type annotations to determine supported event types
        return list(self._handlers.keys()) if self._handlers else []


class EventStore:
    """
    Simple in-memory event store implementation.
    In production, this would be replaced with a persistent store.
    """
    
    def __init__(self):
        self._events: List[DomainEvent] = []
        self._events_by_aggregate: Dict[str, List[DomainEvent]] = defaultdict(list)

    async def save(self, event: DomainEvent) -> None:
        """Save a domain event."""
        self._events.append(event)
        self._events_by_aggregate[event.aggregate_id].append(event)

    async def get_events(self, aggregate_id: str, from_version: int = 0) -> List[DomainEvent]:
        """Get events for an aggregate."""
        events = self._events_by_aggregate.get(aggregate_id, [])
        return [event for event in events if event.version >= from_version]

    async def get_events_by_type(self, event_type: str, limit: int = 100) -> List[DomainEvent]:
        """Get events by type."""
        matching_events = [event for event in self._events if event.event_type == event_type]
        return matching_events[-limit:] if limit else matching_events

    async def get_all_events(self, limit: int = 100) -> List[DomainEvent]:
        """Get all events."""
        return self._events[-limit:] if limit else self._events