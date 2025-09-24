from dataclasses import dataclass, field
from datetime import datetime
import uuid

@dataclass(frozen=True)
class EventEnvelope:
    """
    Standard envelope for all events.
    """
    source: str
    correlation_id: str
    causation_id: str
    schema_version: int
    payload: dict
    event_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    event_type: str = field(init=False)
    occurred_at: datetime = field(default_factory=datetime.utcnow)

    def __post_init__(self):
        object.__setattr__(self, 'event_type', self.__class__.__name__)