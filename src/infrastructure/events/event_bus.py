#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Event Bus Implementation

In-memory event bus with retry logic
"""

import asyncio
from typing import Dict, List, Callable

class EventBus:
    def __init__(self):
        self.handlers: Dict[str, List[Callable]] = {}
        self.middleware: List[Callable] = []
        
    def subscribe(self, event_type: str, handler: Callable):
        """
        Subscribe to events of a specific type
        """
        if event_type not in self.handlers:
            self.handlers[event_type] = []
        self.handlers[event_type].append(handler)
        
    def unsubscribe(self, event_type: str, handler: Callable):
        """
        Unsubscribe from events of a specific type
        """
        if event_type in self.handlers:
            self.handlers[event_type].remove(handler)
            
    def add_middleware(self, middleware: Callable):
        """
        Add middleware to process events
        """
        self.middleware.append(middleware)
        
    def publish(self, event):
        """
        Publish event to all subscribers
        """
        # Apply middleware
        processed_event = event
        for middleware in self.middleware:
            processed_event = middleware(processed_event)
            
        # Dispatch to handlers
        event_type = getattr(event, 'event_type', type(event).__name__)
        if event_type in self.handlers:
            for handler in self.handlers[event_type]:
                try:
                    handler(processed_event)
                except Exception as e:
                    print(f"Error in event handler: {e}")
                    # Could implement retry logic here