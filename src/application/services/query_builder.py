#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Query builder abstractions for market data access."""

from abc import ABC, abstractmethod
from datetime import datetime
from typing import List, Any, Dict, Union
from dataclasses import dataclass
from enum import Enum
import pandas as pd

class TimeFrame(Enum):
    """Supported time aggregation frames."""
    MINUTE = "1min"
    FIVE_MIN = "5min"
    FIFTEEN_MIN = "15min"
    HOUR = "1H"
    DAY = "1D"
    WEEK = "1W"
    MONTH = "1M"

@dataclass
class QueryOptions:
    """Options for customizing query behavior."""
    fill_missing: bool = True  # Fill missing bars
    include_partial: bool = False  # Include partial intervals
    adjust_prices: bool = False  # Adjust for splits/dividends
    include_after_hours: bool = True  # Include non-market hours
    handle_duplicates: str = "last"  # first/last/error

class QueryBuilder(ABC):
    """Abstract base class for building market data queries."""
    
    @abstractmethod
    def add_symbols(self, symbols: List[str]) -> 'QueryBuilder':
        """Add symbols to query."""
        pass
    
    @abstractmethod
    def for_date_range(
        self,
        start_date: Union[str, datetime],
        end_date: Union[str, datetime]
    ) -> 'QueryBuilder':
        """Add date range filter."""
        # Convert string dates to datetime
        if isinstance(start_date, str):
            try:
                start_date = datetime.strptime(start_date, "%Y-%m-%d %H:%M:%S")
            except ValueError:
                start_date = datetime.strptime(start_date, "%Y-%m-%d")
        if isinstance(end_date, str):
            try:
                end_date = datetime.strptime(end_date, "%Y-%m-%d %H:%M:%S")
            except ValueError:
                end_date = datetime.strptime(end_date, "%Y-%m-%d")
        
        self._start_date = start_date
        self._end_date = end_date
        return self
    
    @abstractmethod
    def with_timeframe(self, timeframe: TimeFrame) -> 'QueryBuilder':
        """Set time aggregation frame."""
        pass
    
    @abstractmethod
    def with_columns(self, columns: List[str]) -> 'QueryBuilder':
        """Select specific columns."""
        pass
    
    @abstractmethod
    def with_options(self, options: QueryOptions) -> 'QueryBuilder':
        """Set query options."""
        pass
    
    def add_options(self, options: QueryOptions) -> 'QueryBuilder':
        """Add query options."""
        pass

    @abstractmethod
    def build(self) -> str:
        """Build and return the final query string."""
        pass

class QueryExecutor:
    """Base class for query execution."""
    def execute(self, sql: str) -> pd.DataFrame:
        """Execute SQL query and return DataFrame result."""
        raise NotImplementedError

class QueryResult:
    """Encapsulates query execution result."""
    def __init__(self, data: pd.DataFrame, metadata: Dict[str, Any]):
        self.data = data
        self.metadata = metadata
        
    @property
    def empty(self) -> bool:
        """Whether DataFrame has 0 rows."""
        return self.data.empty
        
    @property
    def columns(self) -> List[str]:
        """Column names in DataFrame."""
        return list(self.data.columns)
        
    def __getattr__(self, name: str) -> Any:
        """Forward attribute access to DataFrame."""
        if hasattr(self.data, name):
            return getattr(self.data, name)
        raise AttributeError(f"'{self.__class__.__name__}' object has no attribute '{name}'")

class QueryExecutor(ABC):
    """Abstract base class for executing queries."""
    
    @abstractmethod
    def execute(self, query: Any) -> QueryResult:
        """Execute query and return result."""
        pass

class MarketDataQuery:
    """
    High-level query object for market data.
    Combines builder and executor in fluent interface.
    """
    def __init__(self, builder: QueryBuilder, executor: QueryExecutor):
        self.builder = builder
        self.executor = executor
        self._current_sql = None
        self._result = None
    
    def for_symbols(self, symbols: List[str]) -> 'MarketDataQuery':
        """Select symbols to query."""
        self.builder.add_symbols(symbols)
        return self
    
    def between_dates(
        self,
        start_date: Union[str, datetime],
        end_date: Union[str, datetime]
    ) -> 'MarketDataQuery':
        """Set date range."""
        self.builder.for_date_range(start_date, end_date)
        return self
    
    def at_timeframe(self, timeframe: TimeFrame) -> 'MarketDataQuery':
        """Set time aggregation."""
        self.builder.with_timeframe(timeframe)
        return self
    
    def select(self, columns: List[str]) -> 'MarketDataQuery':
        """Select columns."""
        self.builder.with_columns(columns)
        return self
    
    def with_options(self, options: QueryOptions) -> 'MarketDataQuery':
        """Set query options."""
        self._options = options
        self.builder.with_options(options)
        return self
    
    def execute(self) -> QueryResult:
        """Build and execute query."""
        if self._result is None:
            result = self.executor.execute(self.sql)
            self._result = result
        return self._result
    
    @property
    def sql(self) -> str:
        """Get the current SQL query string."""
        if self._current_sql is None:
            self._current_sql = self.builder.build()
        return self._current_sql
        
    def reset(self) -> 'MarketDataQuery':
        """Reset query state to allow re-execution."""
        self._current_sql = None
        self._result = None
        return self
        query = self.builder.build()
        return self.executor.execute(query)

# Example query patterns for common use cases
def latest_prices_query(builder: QueryBuilder, symbols: List[str]) -> MarketDataQuery:
    """Build query for latest prices."""
    return MarketDataQuery(builder, QueryExecutor()).for_symbols(symbols)\
        .select(['symbol', 'timestamp', 'close', 'volume'])\
        .with_options(QueryOptions(fill_missing=False))
        
def volume_profile_query(
    builder: QueryBuilder,
    symbol: str,
    days: int = 20
) -> MarketDataQuery:
    """Build query for volume profile analysis."""
    from datetime import datetime, timedelta
    end = datetime.now()
    start = end - timedelta(days=days)
    
    return MarketDataQuery(builder, QueryExecutor())\
        .for_symbols([symbol])\
        .between_dates(start, end)\
        .at_timeframe(TimeFrame.FIVE_MIN)\
        .select(['timestamp', 'close', 'volume'])\
        .with_options(QueryOptions(
            fill_missing=True,
            include_after_hours=False
        ))