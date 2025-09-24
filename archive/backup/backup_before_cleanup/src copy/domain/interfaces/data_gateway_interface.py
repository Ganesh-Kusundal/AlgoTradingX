#!/usr/bin/env python3
"""
Data Gateway Interface - Dependency Injection
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from src.domain.value_objects.market_data.symbol import Symbol as TradingSymbol
from src.domain.value_objects.market_data.timestamp import Timestamp

class IDataGateway(ABC):
    """Interface for data gateway implementations."""
    
    @abstractmethod
    def get_market_data(self, symbol: TradingSymbol, start_time: Timestamp, end_time: Timestamp) -> List[Dict[str, Any]]:
        """Get market data for symbol."""
        pass
    
    @abstractmethod
    def save_market_data(self, data: List[Dict[str, Any]]) -> None:
        """Save market data."""
        pass
    
    @abstractmethod
    def is_connected(self) -> bool:
        """Check if data gateway is connected."""
        pass
