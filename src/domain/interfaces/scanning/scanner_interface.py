#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Market Scanner Domain Interface

Pure domain interface defining the contract for market scanning.
NO implementation details, infrastructure concerns, or external dependencies.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any
from .scan_criteria import ScanCriteria
from .scan_result import ScanResult


class IMarketScanner(ABC):
    """
    Pure domain interface for market scanning operations.
    
    Defines the essential contract that all market scanners must implement,
    regardless of their technical implementation details.
    """
    
    @property
    @abstractmethod
    def scanner_type(self) -> str:
        """
        Return the scanner type identifier.
        
        Returns:
            Scanner type (e.g., 'volume_spike', 'support_resistance', 'momentum')
        """
        pass
    
    @property
    @abstractmethod
    def required_data_periods(self) -> int:
        """
        Return minimum number of data periods required for analysis.
        
        Returns:
            Minimum data periods needed
        """
        pass
    
    @abstractmethod
    def scan(self, criteria: ScanCriteria) -> List[ScanResult]:
        """
        Perform market scan operation according to criteria.
        
        Args:
            criteria: Scanning criteria and parameters
            
        Returns:
            List of scan results ordered by signal strength
            
        Raises:
            ValueError: If criteria are invalid for this scanner
        """
        pass
    
    @abstractmethod
    def validate_criteria(self, criteria: ScanCriteria) -> bool:
        """
        Validate that criteria are appropriate for this scanner.
        
        Args:
            criteria: Criteria to validate
            
        Returns:
            True if criteria are valid for this scanner
        """
        pass
    
    @abstractmethod
    def get_scanner_metadata(self) -> Dict[str, Any]:
        """
        Get scanner metadata and capabilities.
        
        Returns:
            Dictionary containing scanner metadata
        """
        pass

