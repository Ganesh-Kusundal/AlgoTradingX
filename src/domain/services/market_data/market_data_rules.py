#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Market Data Domain Rules

Pure business logic for market data validation, transformation, and calculations.
This service contains no I/O operations and depends only on domain objects.
"""

import pandas as pd
from typing import List, Optional, Dict, Any
from datetime import date, datetime, timedelta
from decimal import Decimal

from ..value_objects.symbol import Symbol
from ..value_objects.date_range import DateRange
from ..value_objects.market_data_point import MarketDataPoint
from ..value_objects.price import Price


class MarketDataRules:
    """
    Domain service containing pure business rules for market data operations.
    
    This service is stateless and contains only pure functions that implement
    business logic without any external dependencies.
    """

    @staticmethod
    def validate_data_quality(data_point: MarketDataPoint) -> bool:
        """
        Validate the quality of a single market data point.
        
        Args:
            data_point: Market data point to validate
            
        Returns:
            True if data point passes quality checks
        """
        # Basic sanity checks
        if data_point.high < data_point.low:
            return False
            
        if data_point.open < 0 or data_point.close < 0:
            return False
            
        if data_point.high < data_point.open or data_point.high < data_point.close:
            return False
            
        if data_point.low > data_point.open or data_point.low > data_point.close:
            return False
            
        if data_point.volume < 0:
            return False
            
        return True

    @staticmethod
    def calculate_derived_metrics(data_points: List[MarketDataPoint]) -> Dict[str, Any]:
        """
        Calculate derived metrics from market data points.
        
        Args:
            data_points: List of market data points
            
        Returns:
            Dictionary containing calculated metrics
        """
        if not data_points:
            return {}
            
        prices = [point.close for point in data_points]
        volumes = [point.volume for point in data_points]
        
        return {
            'price_mean': sum(prices) / len(prices),
            'price_std': MarketDataRules._calculate_std(prices),
            'volume_mean': sum(volumes) / len(volumes),
            'volume_std': MarketDataRules._calculate_std(volumes),
            'price_range': max(prices) - min(prices),
            'total_volume': sum(volumes),
            'data_points_count': len(data_points)
        }

    @staticmethod
    def _calculate_std(values: List[float]) -> float:
        """Calculate standard deviation."""
        if len(values) < 2:
            return 0.0
            
        mean = sum(values) / len(values)
        variance = sum((x - mean) ** 2 for x in values) / (len(values) - 1)
        return variance ** 0.5

    @staticmethod
    def is_trading_day(target_date: date) -> bool:
        """
        Determine if a given date is a trading day.
        
        Args:
            target_date: Date to check
            
        Returns:
            True if it's a trading day (Monday-Friday, excluding holidays)
        """
        # Basic check: Monday=0, Sunday=6
        if target_date.weekday() >= 5:  # Saturday or Sunday
            return False
            
        # TODO: Add holiday calendar logic
        return True

    @staticmethod
    def calculate_returns(data_points: List[MarketDataPoint]) -> List[float]:
        """
        Calculate returns from market data points.
        
        Args:
            data_points: List of market data points (must be sorted by time)
            
        Returns:
            List of returns (one less than input length)
        """
        if len(data_points) < 2:
            return []
            
        returns = []
        for i in range(1, len(data_points)):
            prev_close = data_points[i-1].close
            curr_close = data_points[i].close
            
            if prev_close > 0:
                return_pct = (curr_close - prev_close) / prev_close
                returns.append(return_pct)
            else:
                returns.append(0.0)
                
        return returns

    @staticmethod
    def detect_outliers(data_points: List[MarketDataPoint], std_threshold: float = 3.0) -> List[bool]:
        """
        Detect outliers in market data using standard deviation method.
        
        Args:
            data_points: List of market data points
            std_threshold: Number of standard deviations for outlier detection
            
        Returns:
            List of boolean flags indicating outliers
        """
        if len(data_points) < 3:
            return [False] * len(data_points)
            
        prices = [point.close for point in data_points]
        mean_price = sum(prices) / len(prices)
        std_price = MarketDataRules._calculate_std(prices)
        
        if std_price == 0:
            return [False] * len(data_points)
            
        outliers = []
        for price in prices:
            z_score = abs(price - mean_price) / std_price
            outliers.append(z_score > std_threshold)
            
        return outliers

    @staticmethod
    def validate_symbol_format(symbol: str) -> bool:
        """
        Validate symbol format according to business rules.
        
        Args:
            symbol: Symbol string to validate
            
        Returns:
            True if symbol format is valid
        """
        if not symbol or not isinstance(symbol, str):
            return False
            
        # Basic validation: 1-10 characters, alphanumeric
        if not (1 <= len(symbol) <= 10):
            return False
            
        if not symbol.isalnum():
            return False
            
        return True

    @staticmethod
    def calculate_vwap(data_points: List[MarketDataPoint]) -> Optional[float]:
        """
        Calculate Volume Weighted Average Price.
        
        Args:
            data_points: List of market data points
            
        Returns:
            VWAP value or None if calculation not possible
        """
        if not data_points:
            return None
            
        total_volume = sum(point.volume for point in data_points)
        if total_volume == 0:
            return None
            
        weighted_sum = sum(point.close * point.volume for point in data_points)
        return weighted_sum / total_volume

    @staticmethod
    def is_data_stale(data_point: MarketDataPoint, max_age_hours: int = 24) -> bool:
        """
        Check if market data is stale based on timestamp.
        
        Args:
            data_point: Market data point to check
            max_age_hours: Maximum age in hours before data is considered stale
            
        Returns:
            True if data is stale
        """
        now = datetime.now()
        data_time = data_point.timestamp.to_datetime()
        age = now - data_time
        
        return age.total_seconds() > (max_age_hours * 3600)