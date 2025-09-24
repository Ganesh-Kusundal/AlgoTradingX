#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Market Data Service Port

This module defines the abstract interface for external market data services.
NO implementation details - only the contract for market data operations.

SEPARATION OF CONCERNS:
- Application layer defines WHAT market data operations are needed
- Adapter layer implements HOW external APIs are called
- Domain layer remains pure with no external service knowledge
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Optional, Callable
from datetime import datetime

from src.domain.value_objects.market_data.symbol import Symbol
from src.domain.value_objects.portfolio.price import Price
from src.domain.value_objects.market_data.market_data_point import MarketDataPoint


class MarketDataService(ABC):
    """
    Abstract service interface for external market data operations.
    
    This port defines the contract for market data retrieval from external
    sources without specifying implementation details (API endpoints, keys, etc.).
    """
    
    @abstractmethod
    def get_real_time_price(self, symbol: Symbol) -> Optional[Price]:
        """
        Get real-time price for symbol from external service.
        
        Args:
            symbol: Trading symbol
            
        Returns:
            Current price or None if unavailable
        """
        pass
    
    @abstractmethod
    def get_real_time_prices(self, symbols: List[Symbol]) -> Dict[str, Price]:
        """
        Get real-time prices for multiple symbols.
        
        Args:
            symbols: List of trading symbols
            
        Returns:
            Dictionary mapping symbol strings to current prices
        """
        pass
    
    @abstractmethod
    def get_intraday_data(self, symbol: Symbol, interval: str = "1min") -> List[MarketDataPoint]:
        """
        Get intraday market data from external service.
        
        Args:
            symbol: Trading symbol
            interval: Data interval (1min, 5min, 15min, etc.)
            
        Returns:
            List of intraday market data points
        """
        pass
    
    @abstractmethod
    def get_historical_data(self, symbol: Symbol, 
                          start_date: datetime, 
                          end_date: datetime) -> List[MarketDataPoint]:
        """
        Get historical market data from external service.
        
        Args:
            symbol: Trading symbol
            start_date: Start date for data
            end_date: End date for data
            
        Returns:
            List of historical market data points
        """
        pass
    
    @abstractmethod
    def subscribe_to_real_time_data(self, symbols: List[Symbol], 
                                  callback: Callable[[MarketDataPoint], None]) -> str:
        """
        Subscribe to real-time data feed.
        
        Args:
            symbols: List of symbols to subscribe to
            callback: Function to call when new data arrives
            
        Returns:
            Subscription ID for managing the subscription
        """
        pass
    
    @abstractmethod
    def unsubscribe_from_real_time_data(self, subscription_id: str) -> bool:
        """
        Unsubscribe from real-time data feed.
        
        Args:
            subscription_id: ID of subscription to cancel
            
        Returns:
            True if unsubscribed successfully, False otherwise
        """
        pass
    
    @abstractmethod
    def get_symbol_info(self, symbol: Symbol) -> Optional['SymbolInfo']:
        """
        Get symbol information from external service.
        
        Args:
            symbol: Trading symbol
            
        Returns:
            SymbolInfo with symbol details or None if not found
        """
        pass
    
    @abstractmethod
    def search_symbols(self, query: str) -> List['SymbolInfo']:
        """
        Search for symbols matching query.
        
        Args:
            query: Search query string
            
        Returns:
            List of matching symbol information
        """
        pass
    
    @abstractmethod
    def is_service_available(self) -> bool:
        """
        Check if external market data service is available.
        
        Returns:
            True if service is available, False otherwise
        """
        pass
    
    @abstractmethod
    def get_service_status(self) -> 'ServiceStatus':
        """
        Get current service status information.
        
        Returns:
            ServiceStatus with current service state
        """
        pass


class SymbolInfo:
    """Symbol information from external service."""
    
    def __init__(self, symbol: Symbol, name: str, exchange: str, 
                 currency: str, sector: Optional[str] = None,
                 market_cap: Optional[float] = None):
        self.symbol = symbol
        self.name = name
        self.exchange = exchange
        self.currency = currency
        self.sector = sector
        self.market_cap = market_cap
    
    def is_tradeable(self) -> bool:
        """Check if symbol is tradeable."""
        # Basic check - could be enhanced with more criteria
        return self.exchange is not None and self.currency is not None


class ServiceStatus:
    """External service status information."""
    
    def __init__(self, is_available: bool, last_update: datetime,
                 error_message: Optional[str] = None,
                 rate_limit_remaining: Optional[int] = None):
        self.is_available = is_available
        self.last_update = last_update
        self.error_message = error_message
        self.rate_limit_remaining = rate_limit_remaining
    
    def is_healthy(self) -> bool:
        """Check if service is healthy."""
        return self.is_available and self.error_message is None
    
    def has_rate_limit_issues(self) -> bool:
        """Check if service has rate limit issues."""
        return (self.rate_limit_remaining is not None and 
                self.rate_limit_remaining < 10)