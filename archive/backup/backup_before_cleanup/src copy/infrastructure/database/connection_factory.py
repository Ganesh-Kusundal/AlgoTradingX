#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Database Connection Factory

This module handles ALL database connection concerns.
NO business logic - only infrastructure for data access.

SEPARATION OF CONCERNS:
- Infrastructure layer manages database connections
- Adapters use connection factory for data access
- Business logic has NO knowledge of connection management
"""

import logging
from typing import Optional, Dict, Any
from contextlib import contextmanager
import duckdb
from abc import ABC, abstractmethod

logger = logging.getLogger(__name__)


class ConnectionFactory(ABC):
    """
    Abstract factory for database connections.
    
    Separates connection management from business logic.
    """
    
    @abstractmethod
    @contextmanager
    def create(self):
        """Create a database connection context manager."""
        pass
    
    @abstractmethod
    def create_persistent(self):
        """Create a persistent connection for long-running operations."""
        pass
    
    @abstractmethod
    def close_all(self) -> None:
        """Close all connections."""
        pass


class DuckDBConnectionFactory(ConnectionFactory):
    """
    DuckDB connection factory implementation.
    
    Handles ALL DuckDB-specific connection concerns:
    - Connection pooling
    - Connection configuration
    - Error handling
    - Resource cleanup
    """
    
    def __init__(self, database_path: str, pool_size: int = 5):
        """
        Initialize DuckDB connection factory.
        
        Args:
            database_path: Path to DuckDB database file
            pool_size: Maximum number of connections in pool
        """
        self.database_path = database_path
        self.pool_size = pool_size
        self._connections: Dict[str, duckdb.DuckDBPyConnection] = {}
        self._connection_count = 0
        
        logger.info(f"DuckDB connection factory initialized: {database_path}")
    
    @contextmanager
    def create(self):
        """
        Create a database connection context manager.
        
        Automatically handles connection cleanup.
        """
        connection = None
        try:
            connection = duckdb.connect(self.database_path)
            self._configure_connection(connection)
            yield connection
        except Exception as e:
            logger.error(f"Database connection error: {e}")
            raise
        finally:
            if connection:
                try:
                    connection.close()
                except Exception as e:
                    logger.warning(f"Error closing connection: {e}")
    
    def create_persistent(self) -> duckdb.DuckDBPyConnection:
        """
        Create a persistent connection for long-running operations.
        
        Returns:
            DuckDB connection that must be manually closed
        """
        try:
            if self._connection_count >= self.pool_size:
                logger.warning(f"Connection pool limit reached: {self.pool_size}")
            
            connection = duckdb.connect(self.database_path)
            self._configure_connection(connection)
            
            # Track connection
            connection_id = f"conn_{self._connection_count}"
            self._connections[connection_id] = connection
            self._connection_count += 1
            
            logger.debug(f"Persistent connection created: {connection_id}")
            return connection
            
        except Exception as e:
            logger.error(f"Failed to create persistent connection: {e}")
            raise
    
    def _configure_connection(self, connection: duckdb.DuckDBPyConnection) -> None:
        """
        Configure connection settings.
        
        Args:
            connection: DuckDB connection to configure
        """
        try:
            # Set performance optimizations
            connection.execute("SET memory_limit='2GB'")
            connection.execute("SET threads=4")
            connection.execute("SET enable_progress_bar=false")
            
            # Set transaction isolation
            connection.execute("SET default_transaction_isolation='READ_COMMITTED'")
            
        except Exception as e:
            logger.warning(f"Failed to configure connection: {e}")
    
    def close_all(self) -> None:
        """Close all persistent connections."""
        for connection_id, connection in self._connections.items():
            try:
                connection.close()
                logger.debug(f"Closed connection: {connection_id}")
            except Exception as e:
                logger.warning(f"Error closing connection {connection_id}: {e}")
        
        self._connections.clear()
        self._connection_count = 0
        logger.info("All connections closed")
    
    def get_connection_stats(self) -> Dict[str, Any]:
        """
        Get connection pool statistics.
        
        Returns:
            Dictionary with connection statistics
        """
        return {
            'active_connections': len(self._connections),
            'max_connections': self.pool_size,
            'database_path': self.database_path
        }


class ConnectionManager:
    """
    Singleton connection manager for the application.
    
    Provides centralized connection management across all repositories.
    """
    
    _instance: Optional['ConnectionManager'] = None
    _factories: Dict[str, ConnectionFactory] = {}
    
    def __new__(cls) -> 'ConnectionManager':
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def register_factory(self, name: str, factory: ConnectionFactory) -> None:
        """
        Register a connection factory.
        
        Args:
            name: Factory name
            factory: Connection factory instance
        """
        self._factories[name] = factory
        logger.info(f"Connection factory registered: {name}")
    
    def get_factory(self, name: str) -> ConnectionFactory:
        """
        Get connection factory by name.
        
        Args:
            name: Factory name
            
        Returns:
            Connection factory instance
        """
        if name not in self._factories:
            raise ValueError(f"Connection factory not found: {name}")
        
        return self._factories[name]
    
    def close_all_factories(self) -> None:
        """Close all connection factories."""
        for name, factory in self._factories.items():
            try:
                factory.close_all()
                logger.info(f"Closed factory: {name}")
            except Exception as e:
                logger.error(f"Error closing factory {name}: {e}")
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get statistics for all connection factories.
        
        Returns:
            Dictionary with factory statistics
        """
        stats = {}
        for name, factory in self._factories.items():
            if hasattr(factory, 'get_connection_stats'):
                stats[name] = factory.get_connection_stats()
        
        return stats


# Convenience functions for common usage patterns

def create_duckdb_factory(database_path: str, pool_size: int = 5) -> DuckDBConnectionFactory:
    """
    Create a DuckDB connection factory.
    
    Args:
        database_path: Path to DuckDB database file
        pool_size: Maximum number of connections in pool
        
    Returns:
        DuckDB connection factory
    """
    return DuckDBConnectionFactory(database_path, pool_size)


def get_connection_manager() -> ConnectionManager:
    """
    Get the singleton connection manager.
    
    Returns:
        Connection manager instance
    """
    return ConnectionManager()