import duckdb
from typing import Generator, Dict, Any
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class LiveQueryHandler:
    def __init__(self, db_path: str, symbols: list):
        self.db_path = db_path
        self.symbols = symbols
        try:
            self.conn = duckdb.connect(db_path)
        except Exception:
            # Fallback to in-memory and try mounting parquet data
            self.conn = duckdb.connect(':memory:')
        # Ensure ohlcv view/table exists; if not, mount from data parquets
        try:
            self.conn.execute("SELECT 1 FROM ohlcv LIMIT 1")
        except Exception:
            try:
                self.conn.execute("""
                    CREATE OR REPLACE VIEW ohlcv AS
                    SELECT * FROM read_parquet('data/*_minute.parquet')
                """)
            except Exception:
                pass

    def stream_bars(self, start_time: datetime, end_time: datetime) -> Generator[Dict[str, Any], None, None]:
        # Stream bars continuously from partitioned DB within time range

        symbols_str = ', '.join(f"'{s}'" for s in self.symbols)
        query = f"""
            SELECT timestamp, open, high, low, close, volume, symbol
            FROM ohlcv
            WHERE symbol IN ({symbols_str})
            AND timestamp BETWEEN '{start_time}' AND '{end_time}'
            ORDER BY symbol, timestamp
        """
        try:
            result = self.conn.execute(query)
            while True:
                row = result.fetchone()
                if row is None:
                    break
                yield {
                    'timestamp': row[0],
                    'open': row[1], 'high': row[2], 'low': row[3],
                    'close': row[4], 'volume': row[5], 'symbol': row[6]
                }
                # Sim yield delay for streaming
                import time; time.sleep(0.001)  # Minimal for test perf
            logger.info(f"Streamed {getattr(result, 'rowcount', 0)} bars")
        except Exception as e:
            logger.error(f"Stream query failed: {e}")
            raise

    def close(self):
        self.conn.close()