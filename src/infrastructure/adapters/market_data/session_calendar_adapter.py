#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Session Calendar Adapter

SessionCalendar impl
"""

from src.domains.market_data.models.session_calendar import SessionCalendar
from datetime import datetime, time
from zoneinfo import ZoneInfo

class SessionCalendarAdapter(SessionCalendar):
    def __init__(self):
        self.holidays = set()  # Initialize with actual holidays
        
    def is_trading_time(self, timestamp: datetime) -> bool:
        # Convert to IST timezone
        ist = ZoneInfo("Asia/Kolkata")
        timestamp_ist = timestamp.astimezone(ist)

        # Check if it's a weekend
        if timestamp_ist.weekday() >= 5:  # Saturday or Sunday
            return False
            
        # Check if it's a holiday
        if timestamp_ist.date() in self.holidays:
            return False

        # Market hours in IST (9:15 AM to 3:30 PM)
        market_open = time(9, 15)
        market_close = time(15, 30)

        return market_open <= timestamp_ist.time() <= market_close
        
    def add_holiday(self, holiday_date):
        """
        Add a holiday to the calendar
        """
        self.holidays.add(holiday_date)
        
    def remove_holiday(self, holiday_date):
        """
        Remove a holiday from the calendar
        """
        self.holidays.discard(holiday_date)