import pytest
from datetime import datetime
import uuid
from src.shared.events.event_envelope import EventEnvelope

def test_event_envelope_creation():
    event = EventEnvelope(
        source="test_source",
        correlation_id=str(uuid.uuid4()),
        causation_id=str(uuid.uuid4()),
        schema_version=1,
        payload={'key': 'value'}
    )
    assert event.event_id is not None
    assert event.event_type == "EventEnvelope"
    assert event.source == "test_source"
    assert event.occurred_at is not None
    assert isinstance(event.payload, dict)

def test_event_envelope_immutability():
    event = EventEnvelope(
        source="test_source",
        correlation_id=str(uuid.uuid4()),
        causation_id=str(uuid.uuid4()),
        schema_version=1,
        payload={'key': 'value'}
    )
    with pytest.raises(AttributeError):
        event.event_id = str(uuid.uuid4())

def test_event_envelope_event_type_auto_set():
    class CustomEvent(EventEnvelope):
        pass

    event = CustomEvent(
        source="custom_source",
        correlation_id=str(uuid.uuid4()),
        causation_id=str(uuid.uuid4()),
        schema_version=1,
        payload={}
    )
    assert event.event_type == "CustomEvent"