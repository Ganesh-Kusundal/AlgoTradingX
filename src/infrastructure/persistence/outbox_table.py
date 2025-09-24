
# SQL schema for event outbox
"""
CREATE TABLE event_outbox (
    event_id UUID PRIMARY KEY,
    event_type VARCHAR NOT NULL,
    payload JSONB NOT NULL,
    published_at TIMESTAMP,
    correlation_id UUID NOT NULL
);
"""
