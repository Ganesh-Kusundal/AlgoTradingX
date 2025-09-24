#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Market Data Port

Application-level interface for market data access.
Defines what data capabilities the application layer needs.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from datetime import datetime, date
from dataclasses import dataclass

from src.domain.value_objects.market_data.symbol import Symbol
from src.domain.interfaces.strategy.market_data import Bar


@dataclass
class TradingDay:
    """Represents a complete trading day's data."""
    date: date
    bars: List[Bar]


class MarketDataPort(ABC):
    """
    Application port for market data operations.
    
    Defines WHAT data the application layer needs,
    not HOW to get it (implementation detail).
    """
    
    @abstractmethod
    async def get_historical_data(self,
                                 symbols: List[str],
                                 start_date: str,
                                 end_date: str,
                                 timeframe: str = "1d") -> List[TradingDay]:
        """
        Get historical market data for specified symbols and date range.
        
        Args:
            symbols: List of symbol strings
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format  
            timeframe: Data timeframe (1m, 5m, 1h, 1d, etc.)
            
        Returns:
            List of trading days with bar data
        """
        pass
    
    @abstractmethod
    async def get_current_prices(self, symbols: List[str]) -> Dict[str, float]:
        """
        Get current market prices for specified symbols.
        
        Args:
            symbols: List of symbol strings
            
        Returns:
            Dictionary mapping symbols to current prices
        """
        pass
    
    @abstractmethod
    async def get_available_symbols(self) -> List[str]:
        """
        Get list of all available symbols in the data source.
        
        Returns:
            List of available symbol strings
        """
        pass
    
    @abstractmethod
    async def get_available_date_range(self) -> tuple[str, str]:
        """
        Get the available date range for historical data.
        
        Returns:
            Tuple of (earliest_date, latest_date) in YYYY-MM-DD format
        """
        pass
    
    @abstractmethod
    async def validate_data_availability(self,
                                       symbols: List[str],
                                       start_date: str,
                                       end_date: str) -> Dict[str, Any]:
        """
        Validate that requested data is available.
        
        Args:
            symbols: List of symbol strings
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format
            
        Returns:
            Validation result with available data details
        """
        pass

