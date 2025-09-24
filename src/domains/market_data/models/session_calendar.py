
from datetime import datetime, time
from zoneinfo import ZoneInfo

class SessionCalendar:
    def is_trading_time(self, timestamp: datetime) -> bool:
        # NSE trading hours: 09:15-15:30 IST
        # Handle holidays, pre-open, post-close
        ist = ZoneInfo("Asia/Kolkata")
        timestamp_ist = timestamp.astimezone(ist)

        if timestamp_ist.weekday() >= 5: # Saturday or Sunday
            return False

        # TODO: Add holiday check

        market_open = time(9, 15)
        market_close = time(15, 30)

        return market_open <= timestamp_ist.time() <= market_close
