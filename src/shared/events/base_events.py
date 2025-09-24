
from dataclasses import dataclass
from .event_envelope import EventEnvelope

@dataclass(frozen=True)
class DomainEvent(EventEnvelope):
    """
    Base class for domain events.
    """
    pass

@dataclass(frozen=True)
class IntegrationEvent(EventEnvelope):
    """
    Base class for integration events.
    """
    pass
