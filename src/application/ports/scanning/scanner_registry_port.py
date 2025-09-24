#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Scanner Registry Port - Application Interface

Defines the application-level contract for scanner registry operations.
Manages scanner lifecycle without implementation details.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional, Type
from src.domain.interfaces.scanning import IMarketScanner


class ScannerRegistryPort(ABC):
    """
    Application port for scanner registry operations.
    
    Defines scanner management capabilities needed by the application layer.
    """
    
    @abstractmethod
    async def register_scanner(self, scanner: IMarketScanner) -> bool:
        """
        Register a scanner instance.
        
        Args:
            scanner: Scanner instance to register
            
        Returns:
            True if registration successful
        """
        pass
    
    @abstractmethod
    async def unregister_scanner(self, scanner_type: str) -> bool:
        """
        Unregister a scanner by type.
        
        Args:
            scanner_type: Type of scanner to unregister
            
        Returns:
            True if unregistration successful
        """
        pass
    
    @abstractmethod
    async def get_scanner(self, scanner_type: str) -> Optional[IMarketScanner]:
        """
        Retrieve a scanner by type.
        
        Args:
            scanner_type: Type of scanner to retrieve
            
        Returns:
            Scanner instance or None if not found
        """
        pass
    
    @abstractmethod
    async def get_all_scanners(self) -> Dict[str, IMarketScanner]:
        """
        Get all registered scanners.
        
        Returns:
            Dictionary mapping scanner types to instances
        """
        pass
    
    @abstractmethod
    async def is_scanner_registered(self, scanner_type: str) -> bool:
        """
        Check if scanner is registered.
        
        Args:
            scanner_type: Scanner type to check
            
        Returns:
            True if scanner is registered
        """
        pass
    
    @abstractmethod
    async def get_scanner_metadata(self) -> List[Dict[str, Any]]:
        """
        Get metadata for all registered scanners.
        
        Returns:
            List of scanner metadata dictionaries
        """
        pass
    
    @abstractmethod
    async def get_scanner_health_status(self) -> Dict[str, Dict[str, Any]]:
        """
        Get health status of all registered scanners.
        
        Returns:
            Dictionary mapping scanner types to health status
        """
        pass

