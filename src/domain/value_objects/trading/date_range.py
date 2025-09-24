#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Date Range Value Object

Represents a date range with validation and business rules for trading operations.
Immutable value object following DDD principles.
"""

from dataclasses import dataclass
from datetime import date, datetime, timedelta
from typing import Optional, Iterator, ClassVar, Union
import calendar


@dataclass(frozen=True)
class DateRange:
    """
    Trading date range value object.
    
    Encapsulates date range validation and provides business logic
    for date operations in trading contexts.
    
    Examples:
        >>> range1 = DateRange.from_strings("2024-01-01", "2024-01-31")
        >>> range1.duration_days
        30
        >>> range1.contains(date(2024, 1, 15))
        True
    """
    
    start_date: date
    end_date: date
    
    # Business rules
    MAX_RANGE_DAYS: ClassVar[int] = 365 * 5  # 5 years maximum
    MIN_RANGE_DAYS: ClassVar[int] = 1  # At least 1 day
    
    def __post_init__(self):
        """Validate date range on creation."""
        if not self.is_valid():
            raise ValueError(f"Invalid date range: {self._get_validation_error()}")
    
    def is_valid(self) -> bool:
        """
        Check if date range is valid according to business rules.
        
        Returns:
            True if date range is valid, False otherwise
        """
        # Basic validation
        if not isinstance(self.start_date, date) or not isinstance(self.end_date, date):
            return False
            
        # Start must be before or equal to end
        if self.start_date > self.end_date:
            return False
            
        # Check duration constraints
        duration = self.duration_days
        if duration < self.MIN_RANGE_DAYS or duration > self.MAX_RANGE_DAYS:
            return False
            
        return True
    
    def _get_validation_error(self) -> str:
        """Get detailed validation error message."""
        if not isinstance(self.start_date, date):
            return "start_date must be a date object"
            
        if not isinstance(self.end_date, date):
            return "end_date must be a date object"
            
        if self.start_date > self.end_date:
            return f"start_date ({self.start_date}) must be <= end_date ({self.end_date})"
            
        duration = self.duration_days
        if duration < self.MIN_RANGE_DAYS:
            return f"Date range too short (minimum {self.MIN_RANGE_DAYS} days)"
            
        if duration > self.MAX_RANGE_DAYS:
            return f"Date range too long (maximum {self.MAX_RANGE_DAYS} days)"
            
        return "Unknown validation error"
    
    @property
    def duration_days(self) -> int:
        """
        Calculate duration in days (inclusive).
        
        Returns:
            Number of days in the range
        """
        return (self.end_date - self.start_date).days + 1
    
    @property
    def duration_weeks(self) -> float:
        """
        Calculate duration in weeks.
        
        Returns:
            Number of weeks in the range (fractional)
        """
        return self.duration_days / 7.0
    
    @property
    def duration_months(self) -> float:
        """
        Calculate approximate duration in months.
        
        Returns:
            Approximate number of months in the range
        """
        return self.duration_days / 30.44  # Average days per month
    
    def contains(self, target_date: date) -> bool:
        """
        Check if a date falls within this range (inclusive).
        
        Args:
            target_date: Date to check
            
        Returns:
            True if date is within range, False otherwise
        """
        return self.start_date <= target_date <= self.end_date
    
    def overlaps(self, other: 'DateRange') -> bool:
        """
        Check if this range overlaps with another range.
        
        Args:
            other: Another DateRange to check
            
        Returns:
            True if ranges overlap, False otherwise
        """
        return (self.start_date <= other.end_date and 
                self.end_date >= other.start_date)
    
    def intersection(self, other: 'DateRange') -> Optional['DateRange']:
        """
        Get intersection with another date range.
        
        Args:
            other: Another DateRange
            
        Returns:
            DateRange representing intersection, or None if no overlap
        """
        if not self.overlaps(other):
            return None
            
        start = max(self.start_date, other.start_date)
        end = min(self.end_date, other.end_date)
        
        try:
            return DateRange(start, end)
        except ValueError:
            return None
    
    def union(self, other: 'DateRange') -> 'DateRange':
        """
        Get union with another date range.
        
        Args:
            other: Another DateRange
            
        Returns:
            DateRange spanning both ranges
            
        Raises:
            ValueError: If ranges don't overlap or touch
        """
        # Check if ranges overlap or are adjacent
        gap_days = (other.start_date - self.end_date).days
        if gap_days > 1:
            raise ValueError("Cannot create union of non-overlapping, non-adjacent ranges")
            
        start = min(self.start_date, other.start_date)
        end = max(self.end_date, other.end_date)
        
        return DateRange(start, end)
    
    def extend_by_days(self, days: int) -> 'DateRange':
        """
        Extend range by specified number of days.
        
        Args:
            days: Number of days to extend (positive extends end, negative extends start)
            
        Returns:
            New DateRange extended by the specified days
        """
        if days >= 0:
            return DateRange(self.start_date, self.end_date + timedelta(days=days))
        else:
            return DateRange(self.start_date + timedelta(days=days), self.end_date)
    
    def split_by_months(self) -> Iterator['DateRange']:
        """
        Split range into monthly chunks.
        
        Yields:
            DateRange objects for each month in the range
        """
        current_date = self.start_date
        
        while current_date <= self.end_date:
            # Get last day of current month
            last_day = calendar.monthrange(current_date.year, current_date.month)[1]
            month_end = date(current_date.year, current_date.month, last_day)
            
            # Don't exceed the original end date
            chunk_end = min(month_end, self.end_date)
            
            yield DateRange(current_date, chunk_end)
            
            # Move to first day of next month
            if month_end < self.end_date:
                if current_date.month == 12:
                    current_date = date(current_date.year + 1, 1, 1)
                else:
                    current_date = date(current_date.year, current_date.month + 1, 1)
            else:
                break
    
    def business_days_count(self) -> int:
        """
        Count business days (Monday-Friday) in the range.
        
        Returns:
            Number of business days in the range
        """
        count = 0
        current = self.start_date
        
        while current <= self.end_date:
            if current.weekday() < 5:  # Monday=0, Friday=4
                count += 1
            current += timedelta(days=1)
            
        return count
    
    def to_strings(self) -> tuple[str, str]:
        """
        Convert to string tuple in ISO format.
        
        Returns:
            Tuple of (start_date_str, end_date_str) in YYYY-MM-DD format
        """
        return (self.start_date.isoformat(), self.end_date.isoformat())
    
    @classmethod
    def from_strings(cls, start_str: str, end_str: str) -> 'DateRange':
        """
        Create DateRange from string dates.
        
        Args:
            start_str: Start date in YYYY-MM-DD format
            end_str: End date in YYYY-MM-DD format
            
        Returns:
            DateRange instance
            
        Raises:
            ValueError: If date strings are invalid or range is invalid
        """
        try:
            start_date = datetime.strptime(start_str, '%Y-%m-%d').date()
            end_date = datetime.strptime(end_str, '%Y-%m-%d').date()
            return cls(start_date, end_date)
        except ValueError as e:
            raise ValueError(f"Invalid date format: {e}")
    
    @classmethod
    def from_datetime_strings(cls, start_str: str, end_str: str) -> 'DateRange':
        """
        Create DateRange from datetime strings (extracts date part).
        
        Args:
            start_str: Start datetime in YYYY-MM-DD HH:MM:SS format
            end_str: End datetime in YYYY-MM-DD HH:MM:SS format
            
        Returns:
            DateRange instance
            
        Raises:
            ValueError: If datetime strings are invalid or range is invalid
        """
        try:
            start_date = datetime.strptime(start_str, '%Y-%m-%d %H:%M:%S').date()
            end_date = datetime.strptime(end_str, '%Y-%m-%d %H:%M:%S').date()
            return cls(start_date, end_date)
        except ValueError as e:
            raise ValueError(f"Invalid datetime format: {e}")
    
    @classmethod
    def last_n_days(cls, days: int, end_date: Optional[date] = None) -> 'DateRange':
        """
        Create range for the last N days.
        
        Args:
            days: Number of days to include
            end_date: End date (defaults to today)
            
        Returns:
            DateRange for the last N days
        """
        if end_date is None:
            end_date = date.today()
            
        start_date = end_date - timedelta(days=days - 1)
        return cls(start_date, end_date)
    
    @classmethod
    def current_month(cls) -> 'DateRange':
        """
        Create range for the current month.
        
        Returns:
            DateRange for current month
        """
        today = date.today()
        start_date = date(today.year, today.month, 1)
        last_day = calendar.monthrange(today.year, today.month)[1]
        end_date = date(today.year, today.month, last_day)
        return cls(start_date, end_date)
    
    @classmethod
    def current_year(cls) -> 'DateRange':
        """
        Create range for the current year.
        
        Returns:
            DateRange for current year
        """
        today = date.today()
        start_date = date(today.year, 1, 1)
        end_date = date(today.year, 12, 31)
        return cls(start_date, end_date)
    
    def __str__(self) -> str:
        """String representation."""
        return f"{self.start_date} to {self.end_date}"
    
    def __repr__(self) -> str:
        """Developer representation."""
        return f"DateRange('{self.start_date}', '{self.end_date}')"


# Convenience functions
def create_date_range(start: Union[str, date], end: Union[str, date]) -> DateRange:
    """
    Create DateRange from various input types.
    
    Args:
        start: Start date (string or date object)
        end: End date (string or date object)
        
    Returns:
        DateRange instance
    """
    if isinstance(start, str):
        start = datetime.strptime(start, '%Y-%m-%d').date()
    if isinstance(end, str):
        end = datetime.strptime(end, '%Y-%m-%d').date()
        
    return DateRange(start, end)


def trading_days_in_range(start: date, end: date) -> int:
    """
    Count trading days (business days) between two dates.
    
    Args:
        start: Start date
        end: End date
        
    Returns:
        Number of trading days
    """
    date_range = DateRange(start, end)
    return date_range.business_days_count()
