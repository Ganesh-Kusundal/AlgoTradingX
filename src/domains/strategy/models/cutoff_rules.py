from dataclasses import dataclass
from datetime import datetime, time
from zoneinfo import ZoneInfo

@dataclass(frozen=True)
class ValueObject:
    pass

@dataclass(frozen=True)
class CutoffRules(ValueObject):
    """Time-based restrictions for signal generation"""  
    market_open_buffer_minutes: int = 15    # No signals first 15 mins
    market_close_buffer_minutes: int = 10   # No signals last 10 mins
    lunch_break_trading: bool = False       # Allow signals during lunch?
    
    def allows_signal_at(self, timestamp: datetime) -> bool:
        """Check if signals are allowed at given time"""
        # Convert to IST timezone
        ist = ZoneInfo("Asia/Kolkata")
        timestamp_ist = timestamp.astimezone(ist)
        
        # Check if it's a weekend
        if timestamp_ist.weekday() >= 5:  # Saturday or Sunday
            return False
            
        # Market hours in IST (9:15 AM to 3:30 PM)
        market_open = time(9, 15)
        market_close = time(15, 30)
        
        # Check if within market hours
        if not (market_open <= timestamp_ist.time() <= market_close):
            return False
            
        # Check open buffer
        open_buffer_end = time(9, 15 + self.market_open_buffer_minutes)
        if timestamp_ist.time() <= open_buffer_end:
            return False
            
        # Check close buffer
        close_buffer_start = time(15, 30 - self.market_close_buffer_minutes)
        if timestamp_ist.time() >= close_buffer_start:
            return False
            
        # Check lunch break if applicable
        if not self.lunch_break_trading:
            lunch_start = time(12, 0)   # 12:00 PM
            lunch_end = time(13, 0)     # 1:00 PM
            if lunch_start <= timestamp_ist.time() <= lunch_end:
                return False
                
        return True