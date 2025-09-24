import duckdb
import pandas as pd
import os
from pathlib import Path
from typing import ContextManager, List, Dict, Any
import logging

logger = logging.getLogger(__name__)

class UnifiedDBManager(ContextManager):
    """
    Unified database manager for DuckDB operations.
    Handles connection, mounting (flat/partitioned), schema initialization,
    data loading/querying, and cleanup. Follows SRP with fallback logic.
    """
    def __init__(self, db_path: str = 'data/duckdb/ohlcv.db', use_partitioned: bool = True):
        self.db_path = Path(db_path)
        self.use_partitioned = use_partitioned
        self.conn = None
        self._mounted = False

    def __enter__(self):
        self.connect()
        self.initialize_schema()
        self.mount_data()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()

    def connect(self):
        """Establish connection to DuckDB."""
        if self.conn is None:
            try:
                self.conn = duckdb.connect(str(self.db_path))
                logger.info(f"Connected to {self.db_path}")
            except Exception as e:
                logger.error(f"Connection failed: {e}")
                raise

    def initialize_schema(self):
        """Initialize ohlcv table and indexes."""
        if not self.conn:
            self.connect()
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS ohlcv (
                symbol VARCHAR,
                timestamp TIMESTAMP,
                open DOUBLE, high DOUBLE, low DOUBLE, close DOUBLE, volume DOUBLE,
                date DATE
            )
        """)
        self.conn.execute("CREATE INDEX IF NOT EXISTS idx_timestamp_symbol ON ohlcv (timestamp, symbol)")
        self.conn.execute("CREATE INDEX IF NOT EXISTS idx_symbol ON ohlcv (symbol)")
        logger.info("Schema initialized")

    def mount_data(self, data_dir: str = 'data'):
        """Mount flat or partitioned data."""
        if self._mounted:
            return
        if not self.conn:
            self.connect()
        try:
            if self.use_partitioned and Path(data_dir + '/partitioned').exists():
                self.conn.execute(f"CREATE OR REPLACE VIEW partitioned_db AS SELECT * FROM read_parquet('{data_dir}/partitioned/**/*.parquet', hive_partitioning=true)")
                logger.info("Mounted partitioned data")
            else:
                # Flat mount
                files = [f for f in os.listdir(data_dir) if f.endswith('_minute.parquet')]
                for f in files[:10]:  # Limit for speed
                    symbol = f.replace('_minute.parquet', '')
                    file_path = Path(data_dir) / f
                    self.conn.execute(f"CREATE OR REPLACE VIEW '{symbol}' AS SELECT * FROM read_parquet('{file_path}')")
                self.conn.execute("CREATE OR REPLACE VIEW ohlcv AS " + " UNION ALL ".join([f"(SELECT * FROM '{s}')" for s in files[:3]]))  # Sample
                logger.info("Mounted flat data")
            self._mounted = True
        except Exception as e:
            logger.error(f"Mount failed: {e}")
            raise

    def load_parquet_data(self, parquet_path: str, symbol: str) -> int:
        """Load parquet to ohlcv table."""
        if not self.conn:
            self.connect()
        try:
            self.conn.execute(f"""
                INSERT INTO ohlcv 
                SELECT '{symbol}' as symbol, * FROM read_parquet('{parquet_path}')
                WHERE timestamp IS NOT NULL
            """)
            row_count = self.conn.execute(f"SELECT COUNT(*) FROM read_parquet('{parquet_path}') WHERE timestamp IS NOT NULL").fetchone()[0]
            logger.info(f"Loaded {row_count} rows for {symbol}")
            return row_count
        except Exception as e:
            logger.error(f"Load failed for {symbol}: {e}")
            raise

    def query_data(self, sql: str) -> pd.DataFrame:
        """Execute query."""
        if not self.conn:
            self.connect()
        try:
            df = self.conn.execute(sql).df()
            logger.debug(f"Query success: {sql[:50]}...")
            return df
        except Exception as e:
            logger.error(f"Query failed: {e}")
            raise

    def get_symbols(self) -> List[str]:
        """Get unique symbols."""
        df = self.query_data("SELECT DISTINCT symbol FROM ohlcv ORDER BY symbol")
        return df['symbol'].tolist()

    def get_data_quality_report(self) -> Dict[str, Any]:
        """Quality report."""
        report = {}
        report['total_records'] = self.query_data("SELECT COUNT(*) FROM ohlcv").iloc[0, 0]
        report['unique_symbols'] = self.query_data("SELECT COUNT(DISTINCT symbol) FROM ohlcv").iloc[0, 0]
        date_range = self.query_data("SELECT MIN(timestamp), MAX(timestamp) FROM ohlcv").iloc[0]
        report['date_range'] = {'start': date_range[0], 'end': date_range[1]}
        report['quality_issues'] = self.query_data("""
            SELECT COUNT(*) FROM ohlcv WHERE close <= 0 OR volume < 0
        """).iloc[0, 0]
        return report

    def close(self):
        """Close connection."""
        if self.conn:
            self.conn.close()
            self.conn = None
            logger.info("Connection closed")