#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Clean Data Handler Adapter

This module provides data access through repository interfaces.
NO business logic - only data access coordination.

SEPARATION OF CONCERNS:
- This adapter coordinates data access through repositories
- Business logic remains in domain services
- Infrastructure concerns handled by connection factories
"""

import logging
from typing import List, Optional, Dict, Iterator
from datetime import datetime
from queue import Queue

from src.application.ports.market_data_repository import MarketDataRepository
from src.domain.value_objects.market_data.symbol import Symbol
from src.domain.value_objects.market_data.market_data_point import MarketDataPoint

logger = logging.getLogger(__name__)


class CleanDataHandler:
    """
    Clean data handler that separates data access from business logic.
    
    Uses repository pattern to access data without mixing concerns.
    """
    
    def __init__(self, 
                 market_data_repo: MarketDataRepository,
                 symbols: List[str],
                 events_queue: Optional[Queue] = None):
        """
        Initialize clean data handler.
        
        Args:
            market_data_repo: Repository for market data access
            symbols: List of symbols to track
            events_queue: Optional event queue for publishing events
        """
        self.market_data_repo = market_data_repo
        self.symbols = [Symbol(value=s) for s in symbols]
        self.events_queue = events_queue
        
        # State for iteration
        self._current_data: Dict[str, List[MarketDataPoint]] = {}
        self._current_index = 0
        self._data_loaded = False
        
        logger.info(f"Clean data handler initialized with {len(symbols)} symbols")
    
    def load_historical_data(self, start_date: datetime, end_date: datetime) -> None:
        """
        Load historical data for all symbols.
        
        Args:
            start_date: Start date for data
            end_date: End date for data
        """
        try:
            # Use repository to get data - no SQL or database concerns here
            self._current_data = self.market_data_repo.get_market_data_for_symbols(
                self.symbols, start_date, end_date
            )
            
            self._data_loaded = True
            self._current_index = 0
            
            total_points = sum(len(data) for data in self._current_data.values())
            logger.info(f"Loaded {total_points} data points for {len(self.symbols)} symbols")
            
        except Exception as e:
            logger.error(f"Failed to load historical data: {e}")
            raise
    
    def get_latest_bars(self, symbol: str, count: int = 1) -> List[MarketDataPoint]:
        """
        Get latest N bars for symbol.
        
        Args:
            symbol: Symbol string
            count: Number of bars to retrieve
            
        Returns:
            List of market data points
        """
        try:
            symbol_obj = Symbol(value=symbol)
            return self.market_data_repo.get_latest_bars(symbol_obj, count)
            
        except Exception as e:
            logger.error(f"Failed to get latest bars for {symbol}: {e}")
            return []
    
    def get_latest_bar_values(self, symbol: str, field: str, count: int = 1) -> List[float]:
        """
        Get latest N values for specific field.
        
        Args:
            symbol: Symbol string
            field: Field name (open, high, low, close, volume)
            count: Number of values to retrieve
            
        Returns:
            List of field values
        """
        try:
            symbol_obj = Symbol(value=symbol)
            return self.market_data_repo.get_latest_bar_values(symbol_obj, field, count)
            
        except Exception as e:
            logger.error(f"Failed to get latest {field} values for {symbol}: {e}")
            return []
    
    def get_latest_bar_datetime(self, symbol: str) -> Optional[datetime]:
        """
        Get datetime of latest bar for symbol.
        
        Args:
            symbol: Symbol string
            
        Returns:
            Latest bar datetime or None
        """
        try:
            symbol_obj = Symbol(value=symbol)
            latest_bars = self.market_data_repo.get_latest_bars(symbol_obj, 1)
            
            if latest_bars:
                return latest_bars[0].timestamp
            
            return None
            
        except Exception as e:
            logger.error(f"Failed to get latest datetime for {symbol}: {e}")
            return None
    
    def get_latest_bar_value(self, symbol: str, field: str) -> Optional[float]:
        """
        Get latest value for specific field.
        
        Args:
            symbol: Symbol string
            field: Field name (open, high, low, close, volume)
            
        Returns:
            Latest field value or None
        """
        try:
            values = self.get_latest_bar_values(symbol, field, 1)
            return values[0] if values else None
            
        except Exception as e:
            logger.error(f"Failed to get latest {field} value for {symbol}: {e}")
            return None
    
    def update_bars(self) -> Iterator[MarketDataPoint]:
        """
        Iterate through loaded data chronologically.
        
        Yields:
            Market data points in chronological order
        """
        if not self._data_loaded:
            logger.warning("No data loaded. Call load_historical_data() first.")
            return
        
        # Flatten and sort all data points chronologically
        all_points = []
        for symbol_data in self._current_data.values():
            all_points.extend(symbol_data)
        
        # Sort by timestamp to avoid lookahead bias
        all_points.sort(key=lambda x: x.timestamp)
        
        # Yield points starting from current index
        while self._current_index < len(all_points):
            point = all_points[self._current_index]
            self._current_index += 1
            
            # Publish event if queue provided
            if self.events_queue:
                from src.domain.value_objects.execution.event import MarketEvent
                event = MarketEvent(
                    timestamp=point.timestamp,
                    symbol=point.symbol.value,
                    open=float(point.open.value),
                    high=float(point.high.value),
                    low=float(point.low.value),
                    close=float(point.close.value),
                    volume=point.volume
                )
                self.events_queue.put(event)
            
            yield point
    
    def has_more_data(self) -> bool:
        """
        Check if more data is available.
        
        Returns:
            True if more data available, False otherwise
        """
        if not self._data_loaded:
            return False
        
        total_points = sum(len(data) for data in self._current_data.values())
        return self._current_index < total_points
    
    def reset(self) -> None:
        """Reset data iteration to beginning."""
        self._current_index = 0
        logger.debug("Data handler reset to beginning")
    
    def get_available_symbols(self) -> List[str]:
        """
        Get available symbols from repository.
        
        Returns:
            List of available symbol strings
        """
        try:
            symbols = self.market_data_repo.get_available_symbols()
            return [s.value for s in symbols]
            
        except Exception as e:
            logger.error(f"Failed to get available symbols: {e}")
            return []
    
    def symbol_exists(self, symbol: str) -> bool:
        """
        Check if symbol exists in data source.
        
        Args:
            symbol: Symbol string to check
            
        Returns:
            True if symbol exists, False otherwise
        """
        try:
            symbol_obj = Symbol(value=symbol)
            return self.market_data_repo.symbol_exists(symbol_obj)
            
        except Exception as e:
            logger.error(f"Failed to check if symbol exists {symbol}: {e}")
            return False
    
    def get_date_range(self, symbol: str) -> Optional[tuple[datetime, datetime]]:
        """
        Get available date range for symbol.
        
        Args:
            symbol: Symbol string
            
        Returns:
            Tuple of (start_date, end_date) or None
        """
        try:
            symbol_obj = Symbol(value=symbol)
            return self.market_data_repo.get_date_range(symbol_obj)
            
        except Exception as e:
            logger.error(f"Failed to get date range for {symbol}: {e}")
            return None