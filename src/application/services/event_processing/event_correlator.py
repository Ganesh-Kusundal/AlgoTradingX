#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Event Correlator Service

Correlation + causation tracking
"""

class EventCorrelator:
    def __init__(self):
        self.event_store = {}
        
    def track_correlation(self, event, correlation_id):
        """
        Track event with correlation ID
        """
        self.event_store[event.event_id] = {
            'event': event,
            'correlation_id': correlation_id
        }
        
    def track_causation(self, event, causation_id):
        """
        Track event with causation ID
        """
        if event.event_id in self.event_store:
            self.event_store[event.event_id]['causation_id'] = causation_id
        else:
            self.event_store[event.event_id] = {
                'event': event,
                'causation_id': causation_id
            }
            
    def get_correlation_chain(self, correlation_id):
        """
        Get all events with the same correlation ID
        """
        return [item['event'] for item in self.event_store.values() 
                if item.get('correlation_id') == correlation_id]