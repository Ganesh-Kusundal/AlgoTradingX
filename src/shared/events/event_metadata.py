
from dataclasses import dataclass

@dataclass(frozen=True)
class EventMetadata:
    """
    Metadata for events.
    """
    correlation_id: str
    causation_id: str
    schema_version: int
