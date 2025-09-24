import time
from typing import Generator, List
from datetime import datetime, timedelta

from src.domain.value_objects.execution.event import MarketEvent
from src.database.legacy_duckdb_manager import init_db, mount_data

class LiveSimEngine:
    def __init__(self, symbols: List[str], db_path: str):
        self.symbols = symbols
        # Initialize/mount DuckDB using legacy manager
        self.conn = init_db()
        try:
            mount_data()
        except Exception:
            pass

    def run_live(self, duration_hours: float = 1.0) -> Generator[MarketEvent, None, None]:
        """Simulate live feed: Query latest bars every minute for duration."""

        end_time = datetime.now() + timedelta(hours=duration_hours)
        last_timestamp = datetime.now() - timedelta(days=1)  # Start from yesterday for sim

        while datetime.now() < end_time:
            for symbol in self.symbols:
                # Query latest bar (sim real-time)
                query = f"""
                    SELECT timestamp, open, high, low, close, volume
                    FROM ohlcv
                    WHERE symbol = '{symbol}' AND timestamp > '{last_timestamp}'
                    ORDER BY timestamp DESC LIMIT 1
                """
                try:
                    result = self.conn.execute(query).fetchone()
                    if result:
                        timestamp, o, h, l, c, v = result
                        event = MarketEvent(
                            timestamp=timestamp,
                            symbol=symbol,
                            price_data={'open': o, 'high': h, 'low': l, 'close': c, 'volume': v}
                        )
                        yield event
                        last_timestamp = timestamp
                except Exception as e:
                    print(f"Query error for {symbol}: {e}")  # Log in full impl
                    continue

            time.sleep(60)  # Sim 1-min interval

        try:
            self.conn.close()
        except Exception:
            pass