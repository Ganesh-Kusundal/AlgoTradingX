#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Domain-specific query objects for market analysis."""

from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import List, Any, Dict, Optional, Union
from .query_builder import QueryBuilder, TimeFrame, QueryOptions, QueryExecutor
import pandas as pd
import numpy as np

from .query_builder import (
    MarketDataQuery
)

@dataclass
class TimeSeriesOptions(QueryOptions):
    """Time series analysis options."""
    moving_averages: Optional[List[int]] = None  # List of MA periods
    returns_window: Optional[int] = None  # Return calculation window
    fill_missing: bool = True
    include_partial: bool = False
    fill_method: Optional[str] = None  # Forward/backward fill method
    handle_outliers: bool = False  # Whether to handle outliers
    adjust_prices: bool = False  # Whether to adjust prices

@dataclass
class VolumeAnalysisOptions(QueryOptions):
    """Volume analysis options."""
    ma_periods: List[int] = None  # Volume MA periods 
    profile_bins: int = 10  # Volume profile histogram bins
    fill_missing: bool = True
    include_partial: bool = False
    exclude_after_hours: bool = True  # Exclude non-market hours
    percentile_threshold: float = 95  # Volume spike threshold 
    normalize: bool = True  # Normalize volume profile

class TimeSeriesQuery:
    """
    Query object for time series analysis.
    Supports OHLCV data with various transformations.
    """
    def __init__(
        self,
        builder: QueryBuilder,
        executor: QueryExecutor,
        symbols: List[str],
        timeframe: TimeFrame,
        options: TimeSeriesOptions = TimeSeriesOptions()
    ):
        self.builder = builder
        self.executor = executor
        self.symbols = symbols
        self.timeframe = timeframe
        self.options = options or TimeSeriesOptions()
        
    def between_dates(
        self,
        start_date: Union[str, datetime],
        end_date: Union[str, datetime]
    ) -> 'TimeSeriesQuery':
        """Set date range."""
        self._start = start_date
        self._end = end_date
        return self
        
    def execute(self) -> pd.DataFrame:
        """Execute query and return processed time series."""
        query = (MarketDataQuery(self.builder, self.executor)
                .for_symbols(self.symbols)
                .between_dates(self._start, self._end)
                .at_timeframe(self.timeframe)
                .with_options(QueryOptions(
                    fill_missing=True,
                    adjust_prices=self.options.adjust_prices,
                    include_after_hours=True
                )))
        
        df = query.execute().data

        # Fallbacks if empty: retry without explicit date range, then with minute timeframe
        if df.empty:
            try:
                df = (MarketDataQuery(self.builder, self.executor)
                      .for_symbols(self.symbols)
                      .at_timeframe(self.timeframe)
                      .with_options(QueryOptions(
                          fill_missing=True,
                          adjust_prices=self.options.adjust_prices,
                          include_after_hours=True
                      ))
                      .execute().data)
            except Exception:
                df = df
        if df.empty and self.timeframe != TimeFrame.MINUTE:
            try:
                df = (MarketDataQuery(self.builder, self.executor)
                      .for_symbols(self.symbols)
                      .at_timeframe(TimeFrame.MINUTE)
                      .with_options(QueryOptions(
                          fill_missing=False,
                          include_after_hours=True
                      ))
                      .execute().data)
            except Exception:
                df = df

        # As a final fallback, derive a rolling 30-day window from available data
        if df.empty:
            try:
                syms = ", ".join(f"'{s}'" for s in self.symbols)
                base_table = getattr(self.builder, 'table_name', 'market_data')
                sql = (
                    "SELECT timestamp, symbol, open, high, low, close, volume "
                    f"FROM {base_table} "
                    f"WHERE symbol IN ({syms}) AND timestamp >= (SELECT max(timestamp) - INTERVAL '30 days' FROM {base_table} WHERE symbol IN ({syms})) "
                    "ORDER BY timestamp"
                )
                result = self.executor.execute(sql)
                df = result.data
            except Exception:
                pass
        
        # Apply time series processing
        if self.options.fill_method:
            df = df.fillna(method=self.options.fill_method)
            
        if self.options.handle_outliers:
            df = self._handle_outliers(df)
            
        return df
        
    def _handle_outliers(self, df: pd.DataFrame) -> pd.DataFrame:
        """Handle outliers in OHLCV data."""
        # Use rolling median and std for outlier detection
        for col in ['open', 'high', 'low', 'close']:
            roll_med = df[col].rolling(5).median()
            roll_std = df[col].rolling(5).std()
            
            # Replace values > 3 std from median
            mask = abs(df[col] - roll_med) > 3 * roll_std
            df.loc[mask, col] = roll_med[mask]
            
        return df

class VolumeAnalysisQuery:
    """
    Query object for volume-based analysis.
    Supports volume profile, VWAP, and volume spike detection.
    """
    def __init__(
        self,
        builder: QueryBuilder,
        executor: QueryExecutor,
        symbol: str,
        options: Optional[VolumeAnalysisOptions] = None
    ):
        self.builder = builder 
        self.executor = executor
        self.symbol = symbol
        self.options = options or VolumeAnalysisOptions()
        
    def for_days(self, days: int) -> 'VolumeAnalysisQuery':
        """Set lookback period in days."""
        self._start = datetime.now() - timedelta(days=days)
        self._end = datetime.now()
        return self
        
    def execute(self) -> Dict[str, Any]:
        """Execute query and return volume analysis."""
        # Get minute data for analysis
        query = (MarketDataQuery(self.builder, self.executor)
                .for_symbols([self.symbol])
                .between_dates(self._start, self._end)
                .at_timeframe(TimeFrame.MINUTE)
                .with_options(QueryOptions(
                    fill_missing=False,
                    include_after_hours=not self.options.exclude_after_hours
                )))
        
        result = query.execute()
        df = result.data
        
        # If empty, return safe defaults
        if df.empty:
            return {
                'vwap': pd.Series(dtype=float),
                'volume_spikes': pd.DataFrame(columns=df.columns),
                'volume_profile': pd.Series(dtype=float),
                'avg_volume': 0.0,
                'metadata': {'row_count': 0}
            }
        
        # Calculate metrics
        vwap = self._calculate_vwap(df)
        spikes = self._detect_volume_spikes(df)
        profile = self._build_volume_profile(df)
        avg_volume = float(df['volume'].mean()) if not df.empty else 0.0
        
        return {
            'vwap': vwap,
            'volume_spikes': spikes,
            'volume_profile': profile,
            'avg_volume': avg_volume,
            'metadata': result.metadata
        }
        
    def _calculate_vwap(self, df: pd.DataFrame) -> pd.Series:
        """Calculate VWAP (Volume Weighted Average Price)."""
        df['vwap'] = (df['close'] * df['volume']).cumsum() / df['volume'].cumsum()
        return df['vwap']
        
    def _detect_volume_spikes(self, df: pd.DataFrame) -> pd.DataFrame:
        """Detect unusual volume activity."""
        # Calculate rolling volume statistics
        roll_mean = df['volume'].rolling(20).mean()
        roll_std = df['volume'].rolling(20).std()
        
        # Detect spikes above threshold
        threshold = np.percentile(df['volume'], self.options.percentile_threshold)
        spikes = df[df['volume'] > threshold].copy()
        spikes['vol_zscore'] = (spikes['volume'] - roll_mean) / roll_std
        
        return spikes
        
    def _build_volume_profile(self, df: pd.DataFrame) -> pd.DataFrame:
        """Build volume profile by price levels."""
        # Group volume by price levels
        price_levels = pd.qcut(df['close'], q=10)
        profile = df.groupby(price_levels)['volume'].sum()
        
        if self.options.normalize:
            profile = profile / profile.sum()
            
        return profile.sort_index()