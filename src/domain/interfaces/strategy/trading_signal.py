#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Trading Signal Domain Value Object

Pure domain representation of trading signals.
Canonical implementation replacing all duplicate Signal classes.
"""

from dataclasses import dataclass, field
from typing import Dict, Any, Optional
from enum import Enum
from decimal import Decimal
from datetime import datetime

from src.domain.value_objects.market_data.symbol import Symbol
from src.domain.value_objects.portfolio.price import Price
from src.domain.value_objects.market_data.timestamp import Timestamp


class SignalType(str, Enum):
    """
    Standardized trading signal types.
    
    Canonical enumeration replacing all duplicate SignalType enums.
    """
    BUY = "BUY"
    SELL = "SELL"
    HOLD = "HOLD"
    EXIT = "EXIT"        # For closing positions
    LONG = "LONG"        # Alias for BUY (legacy compatibility)
    SHORT = "SHORT"      # For short selling
    BUY_TO_COVER = "BUY_TO_COVER"  # Cover short position


class SignalStrength(str, Enum):
    """Signal strength categories for business logic."""
    WEAK = "WEAK"        # 0.0 - 0.3
    MODERATE = "MODERATE"  # 0.3 - 0.7  
    STRONG = "STRONG"    # 0.7 - 1.0


@dataclass(frozen=True)
class TradingSignal:
    """
    Immutable trading signal value object.
    
    Canonical implementation replacing all duplicate Signal classes.
    Contains rich domain logic and validation.
    """
    
    # Core signal identification
    symbol: Symbol
    signal_type: SignalType
    strategy_id: str
    
    # Signal metrics
    strength: Decimal = Decimal('0.5')  # 0.0 to 1.0 confidence level
    timestamp: Timestamp = field(default_factory=lambda: Timestamp.now())
    
    # Price information
    entry_price: Optional[Price] = None
    target_price: Optional[Price] = None
    stop_loss_price: Optional[Price] = None
    
    # Signal metadata
    reason: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def __post_init__(self):
        """Validate signal on creation."""
        if not (Decimal('0') <= self.strength <= Decimal('1')):
            raise ValueError("Signal strength must be between 0.0 and 1.0")
        
        if not self.strategy_id:
            raise ValueError("Strategy ID is required")
        
        if self.signal_type in [SignalType.BUY, SignalType.LONG] and self.entry_price is None:
            # Could warn but not fail - some strategies generate signals without specific prices
            pass
    
    def get_strength_category(self) -> SignalStrength:
        """Get categorical strength classification."""
        if self.strength <= Decimal('0.3'):
            return SignalStrength.WEAK
        elif self.strength <= Decimal('0.7'):
            return SignalStrength.MODERATE
        else:
            return SignalStrength.STRONG
    
    def is_entry_signal(self) -> bool:
        """Check if this is an entry signal."""
        return self.signal_type in [SignalType.BUY, SignalType.SELL, 
                                   SignalType.LONG, SignalType.SHORT]
    
    def is_exit_signal(self) -> bool:
        """Check if this is an exit signal."""
        return self.signal_type in [SignalType.EXIT, SignalType.BUY_TO_COVER]
    
    def is_strong_signal(self, threshold: Decimal = Decimal('0.7')) -> bool:
        """Check if signal exceeds strength threshold."""
        return self.strength >= threshold
    
    def is_actionable(self, 
                     min_strength: Decimal = Decimal('0.5'),
                     require_entry_price: bool = True) -> bool:
        """
        Check if signal meets actionable criteria.
        
        Args:
            min_strength: Minimum required signal strength
            require_entry_price: Whether entry price is required
            
        Returns:
            True if signal is actionable
        """
        if self.strength < min_strength:
            return False
            
        if require_entry_price and self.is_entry_signal() and self.entry_price is None:
            return False
            
        return True
    
    def with_updated_strength(self, new_strength: Decimal) -> 'TradingSignal':
        """Create new signal with updated strength (immutable update)."""
        return TradingSignal(
            symbol=self.symbol,
            signal_type=self.signal_type,
            strategy_id=self.strategy_id,
            strength=new_strength,
            timestamp=self.timestamp,
            entry_price=self.entry_price,
            target_price=self.target_price,
            stop_loss_price=self.stop_loss_price,
            reason=self.reason,
            metadata=self.metadata
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            'symbol': self.symbol.value,
            'signal_type': self.signal_type.value,
            'strategy_id': self.strategy_id,
            'strength': float(self.strength),
            'timestamp': str(self.timestamp),
            'entry_price': float(self.entry_price.value) if self.entry_price else None,
            'target_price': float(self.target_price.value) if self.target_price else None,
            'stop_loss_price': float(self.stop_loss_price.value) if self.stop_loss_price else None,
            'reason': self.reason,
            'strength_category': self.get_strength_category().value,
            'is_entry': self.is_entry_signal(),
            'is_exit': self.is_exit_signal(),
            'is_strong': self.is_strong_signal(),
            'is_actionable': self.is_actionable(),
            'metadata': self.metadata
        }

