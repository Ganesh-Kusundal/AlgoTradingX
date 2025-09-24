#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Time Configuration

Timezone + session configuration
"""

from zoneinfo import ZoneInfo

class TimeConfig:
    def __init__(self):
        self.timezone = ZoneInfo("Asia/Kolkata")
        self.market_open_time = "09:15"
        self.market_close_time = "15:30"
        self.session_buffer_minutes = 15
        
    def get_timezone(self):
        """
        Get configured timezone
        """
        return self.timezone
        
    def get_market_hours(self):
        """
        Get market hours configuration
        """
        return {
            "open": self.market_open_time,
            "close": self.market_close_time,
            "buffer": self.session_buffer_minutes
        }