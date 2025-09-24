#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Scan Criteria Value Object

Pure domain value object representing scanning criteria.
Immutable and self-validating according to DDD principles.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from datetime import date
from decimal import Decimal

from src.domain.value_objects.market_data.symbol import Symbol


@dataclass(frozen=True)
class ScanCriteria:
    """
    Immutable value object representing market scanning criteria.
    
    Encapsulates all parameters needed to perform a market scan,
    with built-in validation and business rules.
    """
    
    # Core scanning parameters
    symbols: List[Symbol]
    scan_date: date
    
    # Volume criteria
    min_volume: Optional[int] = None
    volume_spike_threshold: Optional[Decimal] = None
    
    # Price criteria  
    min_price: Optional[Decimal] = None
    max_price: Optional[Decimal] = None
    price_change_threshold: Optional[Decimal] = None
    
    # Technical criteria
    support_resistance_precision: Optional[Decimal] = None
    trend_strength_threshold: Optional[Decimal] = None
    
    # Result filtering
    max_results: int = 50
    min_signal_strength: Decimal = Decimal('0.5')
    
    # Additional metadata
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def __post_init__(self):
        """Validate criteria on creation."""
        if not self.symbols:
            raise ValueError("Symbols list cannot be empty")
        
        if self.max_results <= 0:
            raise ValueError("Max results must be positive")
            
        if not (Decimal('0') <= self.min_signal_strength <= Decimal('1')):
            raise ValueError("Signal strength must be between 0 and 1")
    
    def get_symbol_strings(self) -> List[str]:
        """Get symbol values as strings for compatibility."""
        return [symbol.value for symbol in self.symbols]
    
    def is_volume_scan(self) -> bool:
        """Check if this is a volume-based scan."""
        return (self.min_volume is not None or 
                self.volume_spike_threshold is not None)
    
    def is_price_scan(self) -> bool:
        """Check if this is a price-based scan."""
        return (self.min_price is not None or 
                self.max_price is not None or 
                self.price_change_threshold is not None)
    
    def is_technical_scan(self) -> bool:
        """Check if this is a technical analysis scan."""
        return (self.support_resistance_precision is not None or
                self.trend_strength_threshold is not None)

