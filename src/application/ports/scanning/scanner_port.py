#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Scanner Port - Application Interface

Defines the application-level contract for scanner operations.
Bridges between use cases and scanner implementations.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from datetime import date

from src.domain.interfaces.scanning import IMarketScanner, ScanCriteria, ScanResult


class ScannerPort(ABC):
    """
    Application port for scanner operations.
    
    Defines what scanner capabilities the application layer needs,
    without specifying how they are implemented.
    """
    
    @abstractmethod
    async def execute_scan(self, 
                          scanner_type: str, 
                          criteria: ScanCriteria) -> List[ScanResult]:
        """
        Execute a market scan with specified criteria.
        
        Args:
            scanner_type: Type of scanner to use
            criteria: Scanning criteria and parameters
            
        Returns:
            List of scan results
            
        Raises:
            ValueError: If scanner type is not supported
            RuntimeError: If scan execution fails
        """
        pass
    
    @abstractmethod
    async def execute_multi_scanner_scan(self,
                                       scanner_types: List[str],
                                       criteria: ScanCriteria) -> Dict[str, List[ScanResult]]:
        """
        Execute scan across multiple scanner types.
        
        Args:
            scanner_types: List of scanner types to execute
            criteria: Common scanning criteria
            
        Returns:
            Dictionary mapping scanner type to results
        """
        pass
    
    @abstractmethod
    async def get_available_scanners(self) -> List[Dict[str, Any]]:
        """
        Get list of available scanners and their metadata.
        
        Returns:
            List of scanner information dictionaries
        """
        pass
    
    @abstractmethod
    async def validate_scan_criteria(self, 
                                   scanner_type: str,
                                   criteria: ScanCriteria) -> bool:
        """
        Validate criteria for specific scanner type.
        
        Args:
            scanner_type: Scanner type to validate against
            criteria: Criteria to validate
            
        Returns:
            True if criteria are valid
        """
        pass
    
    @abstractmethod
    async def get_scanner_capabilities(self, scanner_type: str) -> Dict[str, Any]:
        """
        Get capabilities and requirements for specific scanner.
        
        Args:
            scanner_type: Scanner type to query
            
        Returns:
            Dictionary of scanner capabilities
        """
        pass

