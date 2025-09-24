#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Event Dispatcher Service

Domain → Integration event mapping
"""

class EventDispatcher:
    def __init__(self, event_bus):
        self.event_bus = event_bus
        
    def dispatch_domain_event(self, domain_event):
        """
        Map domain event to integration event and publish
        """
        integration_event = self.map_to_integration_event(domain_event)
        self.event_bus.publish(integration_event)
        
    def map_to_integration_event(self, domain_event):
        """
        Map domain event to integration event
        """
        # Implementation here
        pass