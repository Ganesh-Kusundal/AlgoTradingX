#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Core data loading utilities expected by tests.

Provides:
- ConnectionPool: lightweight DuckDB connection pool with context manager.
- load_data(date): returns (prev_day_df, today_df) DataFrames with columns
  [symbol, timestamp, open, high, low, close, volume].
- _load_symbol_data(symbol, data_dir): helper used by tests to read simple parquet.

Note: For real data queries, tests use src.database.duckdb_manager.mount_data/query_data.
"""
from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Optional, Tuple
import duckdb
import pandas as pd
import logging

logger = logging.getLogger(__name__)


@dataclass
class _PooledConn:
    conn: duckdb.DuckDBPyConnection
    pool: 'ConnectionPool'
    def __enter__(self):
        return self.conn
    def __exit__(self, exc_type, exc, tb):
        self.pool.release(self.conn)


class ConnectionPool:
    def __init__(self, pool_size: int = 3, db_path: Optional[str] = None):
        self.pool_size = pool_size
        self.db_path = db_path or ':memory:'
        self._conns = [duckdb.connect(self.db_path) for _ in range(pool_size)]
        self._available = list(self._conns)
        # Create a lightweight CPR view if possible (best effort)
        try:
            self._conns[0].execute("CREATE OR REPLACE VIEW ohlcv AS SELECT * FROM read_parquet('data/*_minute.parquet')")
        except Exception:
            pass

    @property
    def available(self) -> int:
        return len(self._available)

    @contextmanager
    def acquire(self):
        if not self._available:
            # Create a new connection if exhausted
            conn = duckdb.connect(self.db_path)
        else:
            conn = self._available.pop()
        try:
            yield conn
        finally:
            self.release(conn)

    def release(self, conn: duckdb.DuckDBPyConnection):
        try:
            if len(self._available) < self.pool_size:
                self._available.append(conn)
            else:
                conn.close()
        except Exception:
            pass


def _load_symbol_data(symbol: str, data_dir: Path) -> pd.DataFrame:
    """Load a single symbol parquet as used by tests.
    Returns empty DF if missing.
    """
    p = Path(data_dir) / f"{symbol}_minute.parquet"
    if not p.exists():
        return pd.DataFrame()
    try:
        df = pd.read_parquet(p)
        df['symbol'] = symbol
        return df
    except Exception as e:
        logger.error(f"Failed to read parquet {p}: {e}")
        return pd.DataFrame()


def load_data(date_str: str) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Load previous day and today minute bars for all available local parquets.

    This is a simplified implementation: it scans data/*.parquet and splits rows
    into prev_day vs today by date.
    """
    try:
        date = pd.to_datetime(date_str)
    except Exception:
        raise ValueError("Invalid date format")

    data_dir = Path('data')
    if not data_dir.exists():
        # No data available; return empty frames with expected columns
        cols = ['symbol', 'timestamp', 'open', 'high', 'low', 'close', 'volume']
        return pd.DataFrame(columns=cols), pd.DataFrame(columns=cols)

    # Load all *_minute.parquet files
    frames = []
    for p in data_dir.glob('*_minute.parquet'):
        try:
            sym = p.name.replace('_minute.parquet', '')
            df = pd.read_parquet(p)
            df['symbol'] = sym
            frames.append(df)
        except Exception:
            continue

    if not frames:
        cols = ['symbol', 'timestamp', 'open', 'high', 'low', 'close', 'volume']
        return pd.DataFrame(columns=cols), pd.DataFrame(columns=cols)

    all_df = pd.concat(frames, ignore_index=True)
    all_df['timestamp'] = pd.to_datetime(all_df['timestamp'])
    all_df['date'] = all_df['timestamp'].dt.date

    prev_day = (date - pd.Timedelta(days=1)).date()

    prev_df = all_df[all_df['date'] == prev_day].copy()
    today_df = all_df[all_df['date'] == date.date()].copy()

    # Cutoff at 09:50 if timestamp granularity supports
    try:
        cutoff = datetime(date.year, date.month, date.day, 9, 50)
        today_df = today_df[today_df['timestamp'] <= cutoff]
    except Exception:
        pass

    prev_df = prev_df[['symbol', 'timestamp', 'open', 'high', 'low', 'close', 'volume']]
    today_df = today_df[['symbol', 'timestamp', 'open', 'high', 'low', 'close', 'volume']]

    return prev_df.reset_index(drop=True), today_df.reset_index(drop=True)
