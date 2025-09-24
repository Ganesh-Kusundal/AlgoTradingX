#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Support and Resistance Scanner Implementation

Concrete implementation of support/resistance level detection scanner.
Identifies stocks approaching significant support or resistance levels.
"""

import logging
from typing import List, Dict, Any, Optional, Tuple
from decimal import Decimal
from datetime import datetime

from src.domain.interfaces.scanning import ScanCriteria, ScanResult
from src.domain.value_objects.market_data.symbol import Symbol
from src.domain.value_objects.portfolio.price import Price
from .scanner_base_adapter import ScannerBaseAdapter

logger = logging.getLogger(__name__)


class SupportResistanceScanner(ScannerBaseAdapter):
    """
    Support and resistance scanner implementation.
    
    Identifies stocks approaching significant support or resistance levels
    based on historical price action and volume confirmation.
    """
    
    @property
    def scanner_type(self) -> str:
        """Scanner type identifier."""
        return "support_resistance"
    
    @property
    def required_data_periods(self) -> int:
        """Minimum data periods required for analysis."""
        return 50  # Need sufficient data for reliable S/R levels
    
    def validate_criteria(self, criteria: ScanCriteria) -> bool:
        """
        Validate criteria for support/resistance scanning.
        
        Args:
            criteria: Scan criteria to validate
            
        Returns:
            True if criteria are valid for technical scanning
        """
        # Must be a technical scan
        if not criteria.is_technical_scan():
            return False
        
        # Check required parameters
        if criteria.support_resistance_precision is None:
            return False
        
        # Precision should be reasonable (0.1% to 5%)
        precision = criteria.support_resistance_precision
        if not (Decimal('0.001') <= precision <= Decimal('0.05')):
            return False
        
        return True
    
    def _execute_scan(self, criteria: ScanCriteria) -> List[ScanResult]:
        """
        Execute support/resistance scan logic.
        
        Args:
            criteria: Scan criteria
            
        Returns:
            List of support/resistance results
        """
        results = []
        precision = criteria.support_resistance_precision
        
        logger.info(f"Scanning {len(criteria.symbols)} symbols for S/R levels with {precision}% precision")
        
        for symbol in criteria.symbols:
            try:
                result = self._scan_symbol_support_resistance(symbol, precision, criteria.scan_date)
                if result:
                    results.append(result)
            except Exception as e:
                logger.error(f"S/R scan failed for {symbol.value}: {str(e)}")
        
        # Sort by signal strength
        results.sort(key=lambda r: r.signal_strength, reverse=True)
        
        # Limit results
        return results[:criteria.max_results]
    
    def _scan_symbol_support_resistance(self, 
                                      symbol: Symbol, 
                                      precision: Decimal,
                                      scan_date: str) -> Optional[ScanResult]:
        """
        Scan individual symbol for support/resistance levels.
        
        Args:
            symbol: Symbol to scan
            precision: Level precision threshold
            scan_date: Date to scan for
            
        Returns:
            ScanResult if significant level detected, None otherwise
        """
        # Get market data
        market_data = self._get_market_data(symbol.value, self.required_data_periods, scan_date)
        if not market_data or len(market_data) < self.required_data_periods:
            return None
        
        # Current price is from first record (latest)
        current_data = market_data[0]
        current_price = Decimal(str(current_data.get('close', 0)))
        if current_price <= 0:
            return None
        
        # Extract price levels from historical data
        historical_data = market_data[1:]
        price_levels = self._extract_price_levels(historical_data)
        
        # Find significant support/resistance levels
        significant_levels = self._find_significant_levels(
            price_levels, current_price, precision)
        
        if not significant_levels:
            return None
        
        # Get the most significant level (closest to current price)
        closest_level = min(significant_levels, 
                          key=lambda level: abs(level['price'] - current_price))
        
        # Calculate signal strength based on level significance and proximity
        signal_strength = self._calculate_signal_strength(
            current_price, closest_level, precision)
        
        # Calculate confidence based on level strength
        confidence = self._calculate_confidence(closest_level)
        
        # Calculate risk score
        risk_score = self._calculate_risk_score(current_price, closest_level)
        
        # Determine level type
        level_type = "resistance" if closest_level['price'] > current_price else "support"
        
        return ScanResult(
            symbol=symbol,
            scanner_type=self.scanner_type,
            scan_timestamp=datetime.now(),
            signal_strength=signal_strength,
            confidence=confidence,
            risk_score=risk_score,
            current_price=Price(value=current_price),
            target_price=Price(value=closest_level['price']),
            scanner_data={
                'level_type': level_type,
                'level_price': float(closest_level['price']),
                'level_strength': closest_level['strength'],
                'level_touches': closest_level['touches'],
                'distance_percentage': float(abs(closest_level['price'] - current_price) / current_price * 100),
                'all_levels': [{'price': float(level['price']), 
                              'strength': level['strength'], 
                              'type': 'resistance' if level['price'] > current_price else 'support'}
                             for level in significant_levels[:5]]  # Top 5 levels
            },
            metadata={
                'scan_date': scan_date,
                'precision_used': float(precision),
                'data_periods_used': len(historical_data)
            }
        )
    
    def _extract_price_levels(self, historical_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Extract potential support/resistance levels from historical data.
        
        Args:
            historical_data: Historical price data
            
        Returns:
            List of price levels with metadata
        """
        levels = []
        
        # Extract pivot highs and lows
        for i in range(2, len(historical_data) - 2):
            current = historical_data[i]
            high = Decimal(str(current.get('high', 0)))
            low = Decimal(str(current.get('low', 0)))
            
            # Check for pivot high
            if (high > Decimal(str(historical_data[i-1].get('high', 0))) and
                high > Decimal(str(historical_data[i-2].get('high', 0))) and
                high > Decimal(str(historical_data[i+1].get('high', 0))) and
                high > Decimal(str(historical_data[i+2].get('high', 0)))):
                levels.append({
                    'price': high,
                    'type': 'resistance',
                    'volume': current.get('volume', 0),
                    'date': current.get('date'),
                    'touches': 1
                })
            
            # Check for pivot low
            if (low < Decimal(str(historical_data[i-1].get('low', 0))) and
                low < Decimal(str(historical_data[i-2].get('low', 0))) and
                low < Decimal(str(historical_data[i+1].get('low', 0))) and
                low < Decimal(str(historical_data[i+2].get('low', 0)))):
                levels.append({
                    'price': low,
                    'type': 'support',
                    'volume': current.get('volume', 0),
                    'date': current.get('date'),
                    'touches': 1
                })
        
        return levels
    
    def _find_significant_levels(self, 
                               price_levels: List[Dict[str, Any]], 
                               current_price: Decimal, 
                               precision: Decimal) -> List[Dict[str, Any]]:
        """
        Find significant support/resistance levels by clustering nearby levels.
        
        Args:
            price_levels: Raw price levels
            current_price: Current stock price
            precision: Price precision for level clustering
            
        Returns:
            List of significant levels with strength scores
        """
        if not price_levels:
            return []
        
        # Group levels by price proximity
        level_groups = []
        for level in price_levels:
            level_price = level['price']
            
            # Find existing group within precision range
            matched_group = None
            for group in level_groups:
                group_price = sum(l['price'] for l in group) / len(group)
                price_diff = abs(level_price - group_price) / group_price
                if price_diff <= precision:
                    matched_group = group
                    break
            
            if matched_group:
                matched_group.append(level)
            else:
                level_groups.append([level])
        
        # Calculate significance for each group
        significant_levels = []
        for group in level_groups:
            if len(group) >= 2:  # Need at least 2 touches for significance
                avg_price = sum(l['price'] for l in group) / len(group)
                total_volume = sum(l['volume'] for l in group)
                touches = len(group)
                
                # Calculate strength based on touches and volume
                strength = min(touches * 0.3 + (total_volume / 1000000) * 0.1, 1.0)
                
                significant_levels.append({
                    'price': avg_price,
                    'strength': strength,
                    'touches': touches,
                    'total_volume': total_volume
                })
        
        # Filter levels within reasonable distance from current price (max 20%)
        max_distance = current_price * Decimal('0.2')
        nearby_levels = [level for level in significant_levels
                        if abs(level['price'] - current_price) <= max_distance]
        
        return sorted(nearby_levels, key=lambda x: x['strength'], reverse=True)
    
    def _calculate_signal_strength(self, 
                                 current_price: Decimal, 
                                 level: Dict[str, Any], 
                                 precision: Decimal) -> Decimal:
        """Calculate signal strength based on level proximity and significance."""
        level_price = level['price']
        distance = abs(level_price - current_price) / current_price
        
        # Signal strength decreases with distance
        proximity_score = max(Decimal('0.1'), Decimal('1.0') - (distance / precision) * Decimal('0.1'))
        
        # Combine with level strength
        level_strength = Decimal(str(level['strength']))
        signal_strength = (proximity_score * Decimal('0.6') + level_strength * Decimal('0.4'))
        
        return min(signal_strength, Decimal('1.0'))
    
    def _calculate_confidence(self, level: Dict[str, Any]) -> Decimal:
        """Calculate confidence based on level characteristics."""
        touches = level['touches']
        strength = Decimal(str(level['strength']))
        
        # More touches and higher strength = higher confidence
        touch_confidence = min(Decimal(str(touches)) * Decimal('0.2'), Decimal('0.8'))
        confidence = touch_confidence * Decimal('0.6') + strength * Decimal('0.4')
        
        return min(confidence, Decimal('1.0'))
    
    def _calculate_risk_score(self, current_price: Decimal, level: Dict[str, Any]) -> Decimal:
        """Calculate risk score for the signal."""
        level_price = level['price']
        
        # Risk increases as we get closer to resistance or further from support
        if level_price > current_price:  # Resistance
            # Higher risk as we approach resistance
            distance_factor = Decimal('1.0') - abs(level_price - current_price) / current_price / Decimal('0.1')
        else:  # Support
            # Higher risk if support is weak or far away
            distance_factor = abs(level_price - current_price) / current_price / Decimal('0.1')
        
        strength_factor = Decimal('1.0') - Decimal(str(level['strength']))
        
        risk_score = (distance_factor * Decimal('0.6') + strength_factor * Decimal('0.4'))
        return max(Decimal('0.1'), min(risk_score, Decimal('1.0')))

