#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Strategy Registry Port

Application-level interface for strategy registry operations.
Manages strategy lifecycle and discovery.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional, Type

from src.domain.interfaces.strategy import IStrategy


class StrategyRegistryPort(ABC):
    """
    Application port for strategy registry operations.
    
    Defines strategy management capabilities needed by the application layer.
    """
    
    @abstractmethod
    async def register_strategy(self, strategy: IStrategy) -> bool:
        """
        Register a strategy instance.
        
        Args:
            strategy: Strategy instance to register
            
        Returns:
            True if registration successful
        """
        pass
    
    @abstractmethod
    async def register_strategy_class(self, 
                                     strategy_class: Type[IStrategy],
                                     strategy_id: str,
                                     config: Dict[str, Any]) -> bool:
        """
        Register a strategy class for lazy instantiation.
        
        Args:
            strategy_class: Strategy class to register
            strategy_id: Unique strategy identifier
            config: Strategy configuration
            
        Returns:
            True if registration successful
        """
        pass
    
    @abstractmethod
    async def unregister_strategy(self, strategy_id: str) -> bool:
        """
        Unregister a strategy by ID.
        
        Args:
            strategy_id: Strategy ID to unregister
            
        Returns:
            True if unregistration successful
        """
        pass
    
    @abstractmethod
    async def get_strategy(self, strategy_id: str) -> Optional[IStrategy]:
        """
        Retrieve a strategy by ID.
        
        Args:
            strategy_id: Strategy ID to retrieve
            
        Returns:
            Strategy instance or None if not found
        """
        pass
    
    @abstractmethod
    async def get_all_strategies(self) -> Dict[str, IStrategy]:
        """
        Get all registered strategy instances.
        
        Returns:
            Dictionary mapping strategy IDs to instances
        """
        pass
    
    @abstractmethod
    async def list_strategy_ids(self) -> List[str]:
        """
        Get list of all registered strategy IDs.
        
        Returns:
            List of strategy IDs
        """
        pass
    
    @abstractmethod
    async def is_strategy_registered(self, strategy_id: str) -> bool:
        """
        Check if strategy is registered.
        
        Args:
            strategy_id: Strategy ID to check
            
        Returns:
            True if strategy is registered
        """
        pass
    
    @abstractmethod
    async def get_strategy_metadata(self) -> List[Dict[str, Any]]:
        """
        Get metadata for all registered strategies.
        
        Returns:
            List of strategy metadata dictionaries
        """
        pass
    
    @abstractmethod
    async def create_strategy_instance(self,
                                      strategy_id: str,
                                      config: Optional[Dict[str, Any]] = None) -> Optional[IStrategy]:
        """
        Create new strategy instance from registered class.
        
        Args:
            strategy_id: Strategy ID to instantiate
            config: Optional configuration override
            
        Returns:
            New strategy instance or None if not found
        """
        pass

