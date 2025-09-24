#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Scanner Registry Implementation

Concrete implementation of scanner registry with thread safety,
health monitoring, and configuration management.
"""

import logging
import asyncio
from typing import Dict, List, Optional, Any
from threading import RLock
from datetime import datetime

from src.domain.interfaces.scanning import IMarketScanner
from src.application.ports.scanning import ScannerRegistryPort

logger = logging.getLogger(__name__)


class ScannerRegistry(ScannerRegistryPort):
    """
    Thread-safe scanner registry implementation.
    
    Manages scanner lifecycle, health monitoring, and provides
    discovery capabilities for available scanners.
    """
    
    def __init__(self):
        """Initialize scanner registry."""
        self._scanners: Dict[str, IMarketScanner] = {}
        self._scanner_metadata: Dict[str, Dict[str, Any]] = {}
        self._registration_times: Dict[str, datetime] = {}
        self._health_status: Dict[str, Dict[str, Any]] = {}
        self._lock = RLock()
        
        logger.info("Scanner registry initialized")
    
    async def register_scanner(self, scanner: IMarketScanner) -> bool:
        """
        Register a scanner instance with thread safety.
        
        Args:
            scanner: Scanner instance to register
            
        Returns:
            True if registration successful
        """
        try:
            with self._lock:
                scanner_type = scanner.scanner_type
                
                if scanner_type in self._scanners:
                    logger.warning(f"Scanner '{scanner_type}' already registered, replacing")
                
                self._scanners[scanner_type] = scanner
                self._scanner_metadata[scanner_type] = scanner.get_scanner_metadata()
                self._registration_times[scanner_type] = datetime.now()
                
                # Initialize health status
                self._health_status[scanner_type] = {
                    'status': 'HEALTHY',
                    'last_check': datetime.now(),
                    'issues': []
                }
                
                logger.info(f"Registered scanner: {scanner_type}")
                return True
                
        except Exception as e:
            logger.error(f"Failed to register scanner: {str(e)}")
            return False
    
    async def unregister_scanner(self, scanner_type: str) -> bool:
        """
        Unregister a scanner by type.
        
        Args:
            scanner_type: Type of scanner to unregister
            
        Returns:
            True if unregistration successful
        """
        try:
            with self._lock:
                if scanner_type not in self._scanners:
                    logger.warning(f"Scanner '{scanner_type}' not registered")
                    return False
                
                del self._scanners[scanner_type]
                del self._scanner_metadata[scanner_type]
                del self._registration_times[scanner_type]
                
                if scanner_type in self._health_status:
                    del self._health_status[scanner_type]
                
                logger.info(f"Unregistered scanner: {scanner_type}")
                return True
                
        except Exception as e:
            logger.error(f"Failed to unregister scanner '{scanner_type}': {str(e)}")
            return False
    
    async def get_scanner(self, scanner_type: str) -> Optional[IMarketScanner]:
        """
        Retrieve a scanner by type.
        
        Args:
            scanner_type: Type of scanner to retrieve
            
        Returns:
            Scanner instance or None if not found
        """
        with self._lock:
            return self._scanners.get(scanner_type)
    
    async def get_all_scanners(self) -> Dict[str, IMarketScanner]:
        """
        Get all registered scanners.
        
        Returns:
            Dictionary mapping scanner types to instances
        """
        with self._lock:
            return self._scanners.copy()
    
    async def is_scanner_registered(self, scanner_type: str) -> bool:
        """
        Check if scanner is registered.
        
        Args:
            scanner_type: Scanner type to check
            
        Returns:
            True if scanner is registered
        """
        with self._lock:
            return scanner_type in self._scanners
    
    async def get_scanner_metadata(self) -> List[Dict[str, Any]]:
        """
        Get metadata for all registered scanners.
        
        Returns:
            List of scanner metadata dictionaries
        """
        with self._lock:
            metadata_list = []
            for scanner_type, metadata in self._scanner_metadata.items():
                enriched_metadata = metadata.copy()
                enriched_metadata['registration_time'] = self._registration_times[scanner_type].isoformat()
                enriched_metadata['health_status'] = self._health_status.get(scanner_type, {})
                metadata_list.append(enriched_metadata)
            
            return metadata_list
    
    async def get_scanner_health_status(self) -> Dict[str, Dict[str, Any]]:
        """
        Get health status of all registered scanners.
        
        Returns:
            Dictionary mapping scanner types to health status
        """
        with self._lock:
            # Update health status by checking scanner metadata
            for scanner_type, scanner in self._scanners.items():
                try:
                    metadata = scanner.get_scanner_metadata()
                    performance = metadata.get('performance', {})
                    error_rate = performance.get('error_rate', 0)
                    
                    # Determine health based on error rate
                    if error_rate > 0.1:
                        status = 'UNHEALTHY'
                        issues = ['High error rate']
                    elif error_rate > 0.05:
                        status = 'DEGRADED'
                        issues = ['Elevated error rate']
                    else:
                        status = 'HEALTHY'
                        issues = []
                    
                    self._health_status[scanner_type] = {
                        'status': status,
                        'last_check': datetime.now(),
                        'error_rate': error_rate,
                        'scan_count': performance.get('scan_count', 0),
                        'issues': issues
                    }
                    
                except Exception as e:
                    self._health_status[scanner_type] = {
                        'status': 'ERROR',
                        'last_check': datetime.now(),
                        'issues': [f'Health check failed: {str(e)}']
                    }
            
            return self._health_status.copy()
    
    def get_registry_stats(self) -> Dict[str, Any]:
        """
        Get registry statistics.
        
        Returns:
            Dictionary with registry statistics
        """
        with self._lock:
            healthy_count = sum(1 for status in self._health_status.values() 
                              if status.get('status') == 'HEALTHY')
            
            return {
                'total_scanners': len(self._scanners),
                'healthy_scanners': healthy_count,
                'unhealthy_scanners': len(self._scanners) - healthy_count,
                'scanner_types': list(self._scanners.keys()),
                'oldest_registration': min(self._registration_times.values()) if self._registration_times else None,
                'newest_registration': max(self._registration_times.values()) if self._registration_times else None
            }

