#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Scanner Application Service

Implements scanner use cases and orchestrates scanner operations.
Coordinates between domain services, ports, and external systems.
"""

import logging
from typing import List, Dict, Any, Optional
from datetime import date
import asyncio
from concurrent.futures import ThreadPoolExecutor, as_completed

from src.domain.interfaces.scanning import ScanCriteria, ScanResult
from src.application.ports.scanning import ScannerPort, ScannerRegistryPort
from src.application.ports.market_data_service import MarketDataService

logger = logging.getLogger(__name__)


class ScannerApplicationService:
    """
    Application service for market scanner operations.
    
    Implements use cases such as:
    - Execute single scanner
    - Execute multiple scanners in parallel
    - Aggregate and rank results
    - Validate scanner configurations
    """
    
    def __init__(self,
                 scanner_port: ScannerPort,
                 registry_port: ScannerRegistryPort,
                 market_data_service: MarketDataService):
        """
        Initialize scanner application service.
        
        Args:
            scanner_port: Port for scanner operations
            registry_port: Port for scanner registry operations  
            market_data_service: Market data service for validation
        """
        self._scanner_port = scanner_port
        self._registry_port = registry_port
        self._market_data_service = market_data_service
        self._executor = ThreadPoolExecutor(max_workers=4)
        
        logger.info("Scanner application service initialized")
    
    async def execute_single_scan(self,
                                 scanner_type: str,
                                 criteria: ScanCriteria) -> List[ScanResult]:
        """
        Execute scan with single scanner type.
        
        Use case: User wants to scan market with specific scanner
        
        Args:
            scanner_type: Type of scanner to execute
            criteria: Scanning criteria
            
        Returns:
            List of scan results ordered by quality score
        """
        logger.info(f"Executing single scan: {scanner_type}")
        
        # Validate scanner availability
        if not await self._registry_port.is_scanner_registered(scanner_type):
            raise ValueError(f"Scanner type '{scanner_type}' is not available")
        
        # Validate criteria
        is_valid = await self._scanner_port.validate_scan_criteria(scanner_type, criteria)
        if not is_valid:
            raise ValueError(f"Invalid criteria for scanner '{scanner_type}'")
        
        # Execute scan
        results = await self._scanner_port.execute_scan(scanner_type, criteria)
        
        # Sort by quality score (descending)
        sorted_results = sorted(results, 
                               key=lambda r: r.get_quality_score(), 
                               reverse=True)
        
        logger.info(f"Single scan completed: {len(sorted_results)} results")
        return sorted_results
    
    async def execute_multi_scanner_scan(self,
                                       scanner_types: List[str],
                                       criteria: ScanCriteria) -> Dict[str, List[ScanResult]]:
        """
        Execute scan across multiple scanner types in parallel.
        
        Use case: User wants comprehensive scan across multiple strategies
        
        Args:
            scanner_types: List of scanner types to execute
            criteria: Common scanning criteria
            
        Returns:
            Dictionary mapping scanner type to results
        """
        logger.info(f"Executing multi-scanner scan: {scanner_types}")
        
        # Validate all scanners are available
        for scanner_type in scanner_types:
            if not await self._registry_port.is_scanner_registered(scanner_type):
                raise ValueError(f"Scanner type '{scanner_type}' is not available")
        
        # Execute scans in parallel
        results = await self._scanner_port.execute_multi_scanner_scan(
            scanner_types, criteria)
        
        # Sort results within each scanner type
        for scanner_type in results:
            results[scanner_type] = sorted(
                results[scanner_type],
                key=lambda r: r.get_quality_score(),
                reverse=True
            )
        
        total_results = sum(len(r) for r in results.values())
        logger.info(f"Multi-scanner scan completed: {total_results} total results")
        return results
    
    async def get_consolidated_results(self,
                                     scanner_results: Dict[str, List[ScanResult]],
                                     max_results: int = 50) -> List[ScanResult]:
        """
        Consolidate and rank results from multiple scanners.
        
        Use case: User wants top opportunities across all scanners
        
        Args:
            scanner_results: Results from multiple scanners
            max_results: Maximum number of results to return
            
        Returns:
            Consolidated and ranked results
        """
        logger.info("Consolidating scanner results")
        
        all_results = []
        for scanner_type, results in scanner_results.items():
            all_results.extend(results)
        
        # Remove duplicates by symbol (keep highest quality)
        symbol_results = {}
        for result in all_results:
            symbol = result.symbol.value
            if (symbol not in symbol_results or 
                result.get_quality_score() > symbol_results[symbol].get_quality_score()):
                symbol_results[symbol] = result
        
        # Sort by quality score and limit
        consolidated = sorted(
            symbol_results.values(),
            key=lambda r: r.get_quality_score(),
            reverse=True
        )[:max_results]
        
        logger.info(f"Consolidated to {len(consolidated)} unique results")
        return consolidated
    
    async def get_scanner_status(self) -> Dict[str, Any]:
        """
        Get comprehensive status of all scanners.
        
        Use case: Admin wants to monitor scanner health and performance
        
        Returns:
            Scanner status information
        """
        logger.info("Getting scanner status")
        
        # Get basic scanner info
        available_scanners = await self._scanner_port.get_available_scanners()
        health_status = await self._registry_port.get_scanner_health_status()
        scanner_metadata = await self._registry_port.get_scanner_metadata()
        
        return {
            'available_scanners': available_scanners,
            'health_status': health_status,
            'scanner_metadata': scanner_metadata,
            'total_scanners': len(available_scanners)
        }
    
    async def validate_scan_configuration(self,
                                        scanner_type: str,
                                        criteria: ScanCriteria) -> Dict[str, Any]:
        """
        Validate scan configuration before execution.
        
        Use case: User wants to verify scan will work before running
        
        Args:
            scanner_type: Scanner type to validate
            criteria: Criteria to validate
            
        Returns:
            Validation result with details
        """
        logger.info(f"Validating scan configuration: {scanner_type}")
        
        validation_result = {
            'is_valid': False,
            'scanner_available': False,
            'criteria_valid': False,
            'data_available': False,
            'issues': []
        }
        
        # Check scanner availability
        if await self._registry_port.is_scanner_registered(scanner_type):
            validation_result['scanner_available'] = True
        else:
            validation_result['issues'].append(f"Scanner '{scanner_type}' not available")
        
        # Check criteria validity
        if validation_result['scanner_available']:
            criteria_valid = await self._scanner_port.validate_scan_criteria(
                scanner_type, criteria)
            validation_result['criteria_valid'] = criteria_valid
            if not criteria_valid:
                validation_result['issues'].append("Invalid criteria for scanner")
        
        # Check data availability (basic check)
        if len(criteria.symbols) == 0:
            validation_result['issues'].append("No symbols specified for scan")
        else:
            validation_result['data_available'] = True
        
        # Overall validity
        validation_result['is_valid'] = (
            validation_result['scanner_available'] and
            validation_result['criteria_valid'] and
            validation_result['data_available']
        )
        
        return validation_result
    
    async def shutdown(self):
        """Clean up resources."""
        self._executor.shutdown(wait=True)
        logger.info("Scanner application service shut down")

