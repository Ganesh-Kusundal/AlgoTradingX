#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Event Store DuckDB Implementation

Event storage with DuckDB
"""

import duckdb
from src.shared.events.event_envelope import EventEnvelope

class EventStoreDuckDB:
    def __init__(self, db_connection):
        self.db = db_connection
        self._create_tables()
        
    def _create_tables(self):
        """
        Create event store tables
        """
        create_events_table = """
        CREATE TABLE IF NOT EXISTS events (
            event_id UUID PRIMARY KEY,
            event_type VARCHAR NOT NULL,
            payload JSON,
            occurred_at TIMESTAMP NOT NULL,
            correlation_id UUID,
            published BOOLEAN DEFAULT FALSE
        )
        """
        self.db.execute(create_events_table)
        
    def save_event(self, event: EventEnvelope):
        """
        Save event to DuckDB
        """
        insert_sql = """
        INSERT INTO events (event_id, event_type, payload, occurred_at, correlation_id, published)
        VALUES (?, ?, ?, ?, ?, ?)
        """
        self.db.execute(insert_sql, [
            str(event.event_id),
            event.__class__.__name__,
            str(event.__dict__),
            event.occurred_at,
            str(event.correlation_id) if hasattr(event, 'correlation_id') else None,
            False
        ])
        
    def get_events(self, event_type=None, start_time=None, end_time=None):
        """
        Get events from DuckDB
        """
        # Implementation here
        pass
        
    def get_unpublished_events(self):
        """
        Get unpublished events from outbox
        """
        query = "SELECT * FROM events WHERE published = FALSE"
        result = self.db.execute(query).fetchall()
        return result
        
    def mark_as_published(self, event_id):
        """
        Mark event as published
        """
        update_sql = "UPDATE events SET published = TRUE WHERE event_id = ?"
        self.db.execute(update_sql, [str(event_id)])