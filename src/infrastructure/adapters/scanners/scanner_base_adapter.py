#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Base Scanner Adapter

Provides common infrastructure for scanner implementations.
Handles database access, logging, metrics, and error handling.
"""

import logging
from abc import ABC
from typing import List, Dict, Any, Optional
from datetime import datetime

from src.domain.interfaces.scanning import IMarketScanner, ScanCriteria, ScanResult
from src.infrastructure.database.duckdb_data_handler import get_database_manager

logger = logging.getLogger(__name__)


class ScannerBaseAdapter(IMarketScanner, ABC):
    """
    Base adapter providing common infrastructure for scanner implementations.
    
    Provides:
    - Database connection management
    - Logging and metrics collection
    - Error handling and retries
    - Performance monitoring
    - Configuration management
    """
    
    def __init__(self, name: str, config: Optional[Dict[str, Any]] = None):
        """
        Initialize scanner with infrastructure services.
        
        Args:
            name: Scanner name/identifier
            config: Scanner-specific configuration
        """
        self.name = name
        self.config = config or {}
        self._db_manager = get_database_manager()
        
        # Performance tracking
        self._scan_count = 0
        self._total_scan_time = 0.0
        self._last_scan_time: Optional[datetime] = None
        self._error_count = 0
        
        # Caching
        self._cache: Dict[str, Any] = {}
        self._cache_ttl = self.config.get('cache_ttl_seconds', 300)  # 5 minutes
        
        logger.info(f"Initialized scanner adapter: {name}")
    
    def get_scanner_metadata(self) -> Dict[str, Any]:
        """Get scanner metadata including performance metrics."""
        avg_scan_time = (self._total_scan_time / self._scan_count 
                        if self._scan_count > 0 else 0)
        
        return {
            'name': self.name,
            'scanner_type': self.scanner_type,
            'required_data_periods': self.required_data_periods,
            'config': self.config,
            'performance': {
                'scan_count': self._scan_count,
                'average_scan_time_seconds': avg_scan_time,
                'last_scan_time': self._last_scan_time.isoformat() if self._last_scan_time else None,
                'error_count': self._error_count,
                'error_rate': self._error_count / max(self._scan_count, 1)
            },
            'status': self._get_health_status()
        }
    
    def scan(self, criteria: ScanCriteria) -> List[ScanResult]:
        """
        Execute scan with infrastructure support (timing, logging, error handling).
        
        Args:
            criteria: Scan criteria
            
        Returns:
            List of scan results
        """
        start_time = datetime.now()
        
        try:
            logger.info(f"Starting scan with {self.name}: {len(criteria.symbols)} symbols")
            
            # Validate criteria
            if not self.validate_criteria(criteria):
                raise ValueError(f"Invalid criteria for scanner {self.name}")
            
            # Check cache
            cache_key = self._get_cache_key(criteria)
            cached_result = self._get_cached_result(cache_key)
            if cached_result is not None:
                logger.info(f"Returning cached result for {self.name}")
                return cached_result
            
            # Execute actual scan
            results = self._execute_scan(criteria)
            
            # Cache results
            self._cache_result(cache_key, results)
            
            # Update metrics
            scan_duration = (datetime.now() - start_time).total_seconds()
            self._update_metrics(scan_duration)
            
            logger.info(f"Scan completed: {len(results)} results in {scan_duration:.2f}s")
            return results
            
        except Exception as e:
            self._error_count += 1
            logger.error(f"Scan failed for {self.name}: {str(e)}")
            raise
    
    def _execute_scan(self, criteria: ScanCriteria) -> List[ScanResult]:
        """
        Execute the actual scanning logic.
        Must be implemented by concrete scanners.
        
        Args:
            criteria: Scan criteria
            
        Returns:
            List of scan results
        """
        raise NotImplementedError("Concrete scanners must implement _execute_scan")
    
    def _get_market_data(self, 
                        symbol: str, 
                        periods: int,
                        scan_date: str = None) -> Optional[List[Dict[str, Any]]]:
        """
        Get market data for symbol from database.
        
        Args:
            symbol: Symbol to get data for
            periods: Number of periods to retrieve
            scan_date: Date to scan (defaults to latest)
            
        Returns:
            List of market data records or None if unavailable
        """
        try:
            if scan_date:
                query = f"""
                    SELECT * FROM market_data 
                    WHERE symbol = '{symbol}' 
                    AND date <= '{scan_date}'
                    ORDER BY datetime DESC 
                    LIMIT {periods}
                """
            else:
                query = f"""
                    SELECT * FROM market_data 
                    WHERE symbol = '{symbol}' 
                    ORDER BY datetime DESC 
                    LIMIT {periods}
                """
            
            result = self._db_manager.execute_query(query)
            return result.fetchall() if result else None
            
        except Exception as e:
            logger.error(f"Failed to get market data for {symbol}: {str(e)}")
            return None
    
    def _update_metrics(self, scan_duration: float):
        """Update performance metrics."""
        self._scan_count += 1
        self._total_scan_time += scan_duration
        self._last_scan_time = datetime.now()
    
    def _get_cache_key(self, criteria: ScanCriteria) -> str:
        """Generate cache key for criteria."""
        symbol_str = ",".join(sorted(criteria.get_symbol_strings()))
        return f"{self.name}:{criteria.scan_date}:{hash(symbol_str)}"
    
    def _get_cached_result(self, cache_key: str) -> Optional[List[ScanResult]]:
        """Get cached result if still valid."""
        if cache_key in self._cache:
            cached_item = self._cache[cache_key]
            if (datetime.now() - cached_item['timestamp']).total_seconds() < self._cache_ttl:
                return cached_item['results']
            else:
                del self._cache[cache_key]
        return None
    
    def _cache_result(self, cache_key: str, results: List[ScanResult]):
        """Cache scan results."""
        self._cache[cache_key] = {
            'results': results,
            'timestamp': datetime.now()
        }
        
        # Clean up old cache entries
        if len(self._cache) > 100:  # Simple LRU-like cleanup
            oldest_key = min(self._cache.keys(), 
                           key=lambda k: self._cache[k]['timestamp'])
            del self._cache[oldest_key]
    
    def _get_health_status(self) -> str:
        """Get scanner health status."""
        if self._scan_count == 0:
            return "UNKNOWN"
        
        error_rate = self._error_count / self._scan_count
        if error_rate > 0.1:
            return "UNHEALTHY"
        elif error_rate > 0.05:
            return "DEGRADED"
        else:
            return "HEALTHY"

