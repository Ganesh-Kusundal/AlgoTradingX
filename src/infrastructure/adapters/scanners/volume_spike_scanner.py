#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Volume Spike Scanner Implementation

Concrete implementation of volume spike detection scanner.
Identifies stocks with unusual volume activity.
"""

import logging
from typing import List, Dict, Any, Optional
from decimal import Decimal
from datetime import datetime

from src.domain.interfaces.scanning import ScanCriteria, ScanResult
from src.domain.value_objects.market_data.symbol import Symbol
from src.domain.value_objects.portfolio.price import Price
from .scanner_base_adapter import ScannerBaseAdapter

logger = logging.getLogger(__name__)


class VolumeSpikeScanner(ScannerBaseAdapter):
    """
    Volume spike scanner implementation.
    
    Identifies stocks where current volume significantly exceeds
    average volume, indicating potential interest or news.
    """
    
    @property
    def scanner_type(self) -> str:
        """Scanner type identifier."""
        return "volume_spike"
    
    @property
    def required_data_periods(self) -> int:
        """Minimum data periods required for analysis."""
        return 20  # Need 20 periods for reliable volume average
    
    def validate_criteria(self, criteria: ScanCriteria) -> bool:
        """
        Validate criteria for volume spike scanning.
        
        Args:
            criteria: Scan criteria to validate
            
        Returns:
            True if criteria are valid for volume scanning
        """
        # Must be a volume scan
        if not criteria.is_volume_scan():
            return False
        
        # Check required parameters
        if criteria.volume_spike_threshold is None:
            return False
        
        # Threshold should be reasonable (1.5x to 10x)
        threshold = criteria.volume_spike_threshold
        if not (Decimal('1.5') <= threshold <= Decimal('10.0')):
            return False
        
        return True
    
    def _execute_scan(self, criteria: ScanCriteria) -> List[ScanResult]:
        """
        Execute volume spike scan logic.
        
        Args:
            criteria: Scan criteria
            
        Returns:
            List of volume spike results
        """
        results = []
        threshold = criteria.volume_spike_threshold
        
        logger.info(f"Scanning {len(criteria.symbols)} symbols for volume spikes >= {threshold}x")
        
        for symbol in criteria.symbols:
            try:
                result = self._scan_symbol_volume_spike(symbol, threshold, criteria.scan_date)
                if result:
                    results.append(result)
            except Exception as e:
                logger.error(f"Volume spike scan failed for {symbol.value}: {str(e)}")
        
        # Sort by signal strength (volume ratio)
        results.sort(key=lambda r: r.signal_strength, reverse=True)
        
        # Limit results
        return results[:criteria.max_results]
    
    def _scan_symbol_volume_spike(self, 
                                 symbol: Symbol, 
                                 threshold: Decimal,
                                 scan_date: str) -> Optional[ScanResult]:
        """
        Scan individual symbol for volume spike.
        
        Args:
            symbol: Symbol to scan
            threshold: Volume spike threshold
            scan_date: Date to scan for
            
        Returns:
            ScanResult if spike detected, None otherwise
        """
        # Get market data
        market_data = self._get_market_data(symbol.value, self.required_data_periods, scan_date)
        if not market_data or len(market_data) < self.required_data_periods:
            return None
        
        # Current day is first record (latest)
        current_data = market_data[0]
        historical_data = market_data[1:]  # Previous days
        
        # Calculate metrics
        current_volume = current_data.get('volume', 0)
        if current_volume == 0:
            return None
        
        # Calculate average volume from historical data
        historical_volumes = [d.get('volume', 0) for d in historical_data if d.get('volume', 0) > 0]
        if len(historical_volumes) < 10:  # Need reasonable sample
            return None
        
        avg_volume = sum(historical_volumes) / len(historical_volumes)
        if avg_volume == 0:
            return None
        
        # Calculate volume ratio
        volume_ratio = Decimal(str(current_volume / avg_volume))
        
        # Check if spike exceeds threshold
        if volume_ratio < threshold:
            return None
        
        # Calculate signal strength (normalized volume ratio)
        max_ratio = Decimal('10.0')  # Cap at 10x for normalization
        signal_strength = min(volume_ratio / max_ratio, Decimal('1.0'))
        
        # Calculate confidence based on consistency
        confidence = self._calculate_volume_confidence(historical_volumes, current_volume)
        
        # Calculate risk score (higher volume spikes can be riskier)
        risk_score = min(volume_ratio / Decimal('5.0'), Decimal('1.0'))
        
        # Create result
        return ScanResult(
            symbol=symbol,
            scanner_type=self.scanner_type,
            scan_timestamp=datetime.now(),
            signal_strength=signal_strength,
            confidence=confidence,
            risk_score=risk_score,
            current_price=Price(value=Decimal(str(current_data.get('close', 0)))),
            current_volume=current_volume,
            average_volume=int(avg_volume),
            volume_ratio=volume_ratio,
            scanner_data={
                'volume_spike_threshold': float(threshold),
                'volume_ratio': float(volume_ratio),
                'historical_avg_volume': int(avg_volume),
                'volume_percentile': self._calculate_volume_percentile(historical_volumes, current_volume)
            },
            metadata={
                'scan_date': scan_date,
                'data_periods_used': len(historical_data)
            }
        )
    
    def _calculate_volume_confidence(self, historical_volumes: List[int], current_volume: int) -> Decimal:
        """
        Calculate confidence based on volume consistency.
        
        Args:
            historical_volumes: Historical volume data
            current_volume: Current volume
            
        Returns:
            Confidence score (0-1)
        """
        if not historical_volumes:
            return Decimal('0.5')
        
        # Calculate volume standard deviation
        avg_volume = sum(historical_volumes) / len(historical_volumes)
        variance = sum((v - avg_volume) ** 2 for v in historical_volumes) / len(historical_volumes)
        std_dev = variance ** 0.5
        
        # Lower standard deviation = higher confidence
        # Normalize by average volume
        if avg_volume == 0:
            return Decimal('0.5')
        
        coefficient_of_variation = std_dev / avg_volume
        
        # Convert to confidence (lower CV = higher confidence)
        confidence = max(Decimal('0.1'), Decimal('1.0') - Decimal(str(coefficient_of_variation)))
        return min(confidence, Decimal('1.0'))
    
    def _calculate_volume_percentile(self, historical_volumes: List[int], current_volume: int) -> float:
        """Calculate what percentile the current volume represents."""
        if not historical_volumes:
            return 50.0
        
        # Count how many historical volumes are below current
        below_count = sum(1 for v in historical_volumes if v < current_volume)
        percentile = (below_count / len(historical_volumes)) * 100
        
        return percentile

