#!/usr/bin/env python3
"""
Dependency Injection Container
Manages dependencies and provides dependency injection
"""

from typing import Dict, Type, Any, Callable, Optional
import logging

logger = logging.getLogger(__name__)


class DependencyContainer:
    """Dependency injection container."""
    
    def __init__(self):
        self._services: Dict[Type, Any] = {}
        self._factories: Dict[Type, Callable] = {}
        self._singletons: Dict[Type, Any] = {}
    
    def register_singleton(self, interface: Type, implementation: Type) -> None:
        """Register singleton service."""
        self._services[interface] = implementation
        logger.info(f"Registered singleton: {interface.__name__} -> {implementation.__name__}")
    
    def register_factory(self, interface: Type, factory: Callable) -> None:
        """Register factory for service."""
        self._factories[interface] = factory
        logger.info(f"Registered factory: {interface.__name__}")
    
    def get(self, interface: Type[T]) -> T:
        """Get service instance."""
        # Check if already instantiated singleton
        if interface in self._singletons:
            return self._singletons[interface]
        
        # Check if we have a factory
        if interface in self._factories:
            instance = self._factories[interface]()
            self._singletons[interface] = instance
            return instance
        
        # Check if we have a registered implementation
        if interface in self._services:
            implementation = self._services[interface]
            instance = implementation()
            self._singletons[interface] = instance
            return instance
        
        raise ValueError(f"No registration found for {interface.__name__}")
    
    def create_instance(self, interface: Type[T], **kwargs) -> T:
        """Create new instance (not singleton)."""
        if interface in self._factories:
            return self._factories[interface](**kwargs)
        
        if interface in self._services:
            implementation = self._services[interface]
            return implementation(**kwargs)
        
        raise ValueError(f"No registration found for {interface.__name__}")


# Global container instance
container = DependencyContainer()
