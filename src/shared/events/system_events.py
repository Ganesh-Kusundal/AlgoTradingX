
from dataclasses import dataclass
from .base_events import DomainEvent

@dataclass(frozen=True)
class SystemStarted(DomainEvent):
    """
    Event for when the system starts.
    """
    pass

@dataclass(frozen=True)
class SystemShutdown(DomainEvent):
    """
    Event for when the system shuts down.
    """
    pass
