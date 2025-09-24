#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Outbox Publisher Implementation

Transactional outbox implementation
"""

class OutboxPublisher:
    def __init__(self, event_store):
        self.event_store = event_store
        
    def publish(self, event) -> None:
        """
        Store event in outbox within same transaction
        """
        # Store in outbox within same transaction
        self.event_store.save_event(event)
        # Background process publishes to external systems
        
    def process_outbox(self):
        """
        Process unpublished events in outbox
        """
        unpublished_events = self.event_store.get_unpublished_events()
        for event in unpublished_events:
            try:
                # Publish to external systems
                self._publish_to_external(event)
                # Mark as published
                self.event_store.mark_as_published(event.event_id)
            except Exception as e:
                print(f"Failed to publish event {event.event_id}: {e}")
                # Could implement retry logic with exponential backoff
                
    def _publish_to_external(self, event):
        """
        Publish event to external systems
        """
        # Implementation for publishing to external systems
        pass