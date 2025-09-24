#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Scan Result Value Object

Pure domain value object representing a market scanning result.
Immutable and rich with domain logic according to DDD principles.
"""

from dataclasses import dataclass, field
from typing import Dict, Any, Optional
from datetime import datetime
from decimal import Decimal

from src.domain.value_objects.market_data.symbol import Symbol
from src.domain.value_objects.portfolio.price import Price


@dataclass(frozen=True)
class ScanResult:
    """
    Immutable value object representing a market scan result.
    
    Contains all information about a scanner finding, including
    signal strength, confidence metrics, and supporting data.
    """
    
    # Core identification
    symbol: Symbol
    scanner_type: str
    scan_timestamp: datetime = field(default_factory=datetime.utcnow)
    
    # Signal metrics
    signal_strength: Decimal = Decimal('0.5')  # 0-1 scale
    confidence: Decimal = Decimal('0.5')       # 0-1 scale
    risk_score: Decimal = Decimal('0.5')       # 0-1 scale (higher = riskier)
    
    # Price information
    current_price: Optional[Price] = None
    target_price: Optional[Price] = None
    stop_loss_price: Optional[Price] = None
    
    # Volume information
    current_volume: Optional[int] = None
    average_volume: Optional[int] = None
    volume_ratio: Optional[Decimal] = None
    
    # Technical indicators
    rsi: Optional[Decimal] = None
    macd: Optional[Dict[str, Decimal]] = None
    bollinger_bands: Optional[Dict[str, Decimal]] = None
    
    # Scanner-specific data
    scanner_data: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def __post_init__(self):
        """Validate result on creation."""
        if not (Decimal('0') <= self.signal_strength <= Decimal('1')):
            raise ValueError("Signal strength must be between 0 and 1")
            
        if not (Decimal('0') <= self.confidence <= Decimal('1')):
            raise ValueError("Confidence must be between 0 and 1")
            
        if not (Decimal('0') <= self.risk_score <= Decimal('1')):
            raise ValueError("Risk score must be between 0 and 1")
    
    def is_strong_signal(self, threshold: Decimal = Decimal('0.7')) -> bool:
        """Check if this is a strong signal."""
        return self.signal_strength >= threshold
    
    def is_high_confidence(self, threshold: Decimal = Decimal('0.8')) -> bool:
        """Check if this is high confidence."""
        return self.confidence >= threshold
    
    def is_low_risk(self, threshold: Decimal = Decimal('0.3')) -> bool:
        """Check if this is low risk."""
        return self.risk_score <= threshold
    
    def get_quality_score(self) -> Decimal:
        """
        Calculate overall quality score combining strength, confidence, and risk.
        
        Returns:
            Quality score between 0 and 1
        """
        # Weight: 40% signal strength, 30% confidence, 30% inverse risk
        return (
            self.signal_strength * Decimal('0.4') +
            self.confidence * Decimal('0.3') +
            (Decimal('1') - self.risk_score) * Decimal('0.3')
        )
    
    def is_actionable(self, 
                     min_strength: Decimal = Decimal('0.6'),
                     min_confidence: Decimal = Decimal('0.7'),
                     max_risk: Decimal = Decimal('0.4')) -> bool:
        """
        Check if this result meets actionable criteria.
        
        Args:
            min_strength: Minimum signal strength required
            min_confidence: Minimum confidence required  
            max_risk: Maximum acceptable risk
            
        Returns:
            True if result is actionable
        """
        return (self.signal_strength >= min_strength and
                self.confidence >= min_confidence and
                self.risk_score <= max_risk)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            'symbol': self.symbol.value,
            'scanner_type': self.scanner_type,
            'scan_timestamp': self.scan_timestamp.isoformat(),
            'signal_strength': float(self.signal_strength),
            'confidence': float(self.confidence),
            'risk_score': float(self.risk_score),
            'current_price': float(self.current_price.value) if self.current_price else None,
            'current_volume': self.current_volume,
            'quality_score': float(self.get_quality_score()),
            'is_actionable': self.is_actionable(),
            'scanner_data': self.scanner_data,
            'metadata': self.metadata
        }

