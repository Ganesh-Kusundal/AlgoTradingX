"""
Domain Event Base Class - Event-Driven Architecture Foundation
Implements SOLID principles and DDD patterns
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, Any, List
from uuid import UUID, uuid4
import json


@dataclass(frozen=True)
class DomainEvent(ABC):
    """
    Base class for all domain events.
    Follows DDD principles and immutable design.
    """
    event_id: UUID = field(default_factory=uuid4)
    occurred_at: datetime = field(default_factory=datetime.utcnow)
    version: int = field(default=1)
    metadata: Dict[str, Any] = field(default_factory=dict)
    event_type: str = field(init=False)
    aggregate_id: str = field(init=False)

    def __post_init__(self):
        """Set event type automatically."""
        object.__setattr__(self, 'event_type', self.__class__.__name__)

    @abstractmethod
    def to_dict(self) -> Dict[str, Any]:
        """Convert event to dictionary for serialization."""
        pass

    @classmethod
    @abstractmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'DomainEvent':
        """Create event from dictionary."""
        pass

    def to_json(self) -> str:
        """Serialize event to JSON."""
        return json.dumps(self.to_dict(), default=str)

    @classmethod
    def from_json(cls, json_str: str) -> 'DomainEvent':
        """Deserialize event from JSON."""
        return cls.from_dict(json.loads(json_str))


@dataclass(frozen=True)
class EventMetadata:
    """Metadata for domain events."""
    correlation_id: UUID = field(default_factory=uuid4)
    causation_id: UUID = field(default_factory=uuid4)
    user_id: str = field(default="system")
    source: str = field(default="trading_system")
    tags: List[str] = field(default_factory=list)


class EventHandler(ABC):
    """
    Base class for event handlers.
    Follows Single Responsibility Principle.
    """
    
    @abstractmethod
    def can_handle(self, event: DomainEvent) -> bool:
        """Check if this handler can process the event."""
        pass

    @abstractmethod
    async def handle(self, event: DomainEvent) -> None:
        """Handle the domain event."""
        pass


class EventBus(ABC):
    """
    Event bus interface following Dependency Inversion Principle.
    """
    
    @abstractmethod
    async def publish(self, event: DomainEvent) -> None:
        """Publish a domain event."""
        pass

    @abstractmethod
    async def subscribe(self, handler: EventHandler) -> None:
        """Subscribe an event handler."""
        pass

    @abstractmethod
    async def unsubscribe(self, handler: EventHandler) -> None:
        """Unsubscribe an event handler."""
        pass


class EventStore(ABC):
    """
    Event store interface for persistence.
    """
    
    @abstractmethod
    async def save(self, event: DomainEvent) -> None:
        """Save a domain event."""
        pass

    @abstractmethod
    async def get_events(self, aggregate_id: str, from_version: int = 0) -> List[DomainEvent]:
        """Get events for an aggregate."""
        pass

    @abstractmethod
    async def get_events_by_type(self, event_type: str, limit: int = 100) -> List[DomainEvent]:
        """Get events by type."""
        pass