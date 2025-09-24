"""
Repository Interface - SOLID Principles Implementation
Follows Interface Segregation Principle (ISP) and Dependency Inversion Principle (DIP)
"""

from abc import ABC, abstractmethod
from typing import Generic, TypeVar, List, Optional, Dict, Any
from uuid import UUID

T = TypeVar('T')


class Repository(ABC, Generic[T]):
    """
    Generic repository interface following SOLID principles.
    Implements Interface Segregation Principle by providing focused interfaces.
    """
    
    @abstractmethod
    async def save(self, entity: T) -> T:
        """Save an entity."""
        pass

    @abstractmethod
    async def find_by_id(self, entity_id: UUID) -> Optional[T]:
        """Find entity by ID."""
        pass

    @abstractmethod
    async def find_all(self, limit: int = 100, offset: int = 0) -> List[T]:
        """Find all entities with pagination."""
        pass

    @abstractmethod
    async def delete(self, entity_id: UUID) -> bool:
        """Delete entity by ID."""
        pass

    @abstractmethod
    async def exists(self, entity_id: UUID) -> bool:
        """Check if entity exists."""
        pass


class ReadOnlyRepository(ABC, Generic[T]):
    """
    Read-only repository interface following Interface Segregation Principle.
    For scenarios where only read operations are needed.
    """
    
    @abstractmethod
    async def find_by_id(self, entity_id: UUID) -> Optional[T]:
        """Find entity by ID."""
        pass

    @abstractmethod
    async def find_all(self, limit: int = 100, offset: int = 0) -> List[T]:
        """Find all entities with pagination."""
        pass

    @abstractmethod
    async def find_by_criteria(self, criteria: Dict[str, Any]) -> List[T]:
        """Find entities by criteria."""
        pass

    @abstractmethod
    async def count(self) -> int:
        """Count total entities."""
        pass


class WriteOnlyRepository(ABC, Generic[T]):
    """
    Write-only repository interface following Interface Segregation Principle.
    For scenarios where only write operations are needed.
    """
    
    @abstractmethod
    async def save(self, entity: T) -> T:
        """Save an entity."""
        pass

    @abstractmethod
    async def delete(self, entity_id: UUID) -> bool:
        """Delete entity by ID."""
        pass

    @abstractmethod
    async def update(self, entity: T) -> T:
        """Update an entity."""
        pass


class UnitOfWork(ABC):
    """
    Unit of Work pattern implementation.
    Ensures transactional consistency.
    """
    
    @abstractmethod
    async def __aenter__(self):
        """Enter async context manager."""
        pass

    @abstractmethod
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Exit async context manager."""
        pass

    @abstractmethod
    async def commit(self) -> None:
        """Commit the transaction."""
        pass

    @abstractmethod
    async def rollback(self) -> None:
        """Rollback the transaction."""
        pass

    @abstractmethod
    def get_repository(self, entity_type: type) -> Repository:
        """Get repository for entity type."""
        pass