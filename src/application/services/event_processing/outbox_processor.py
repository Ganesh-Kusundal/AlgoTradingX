#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Outbox Processor Service

Reliable event publication
"""

class OutboxProcessor:
    def __init__(self, event_store, event_publisher):
        self.event_store = event_store
        self.event_publisher = event_publisher
        
    def process_outbox(self):
        """
        Process unpublished events in outbox
        """
        unpublished_events = self.event_store.get_unpublished_events()
        for event in unpublished_events:
            try:
                self.event_publisher.publish(event)
                self.event_store.mark_as_published(event.event_id)
            except Exception as e:
                # Log error and continue with other events
                print(f"Failed to publish event {event.event_id}: {e}")
                
    def add_to_outbox(self, event):
        """
        Add event to outbox for reliable publication
        """
        self.event_store.save_event(event)