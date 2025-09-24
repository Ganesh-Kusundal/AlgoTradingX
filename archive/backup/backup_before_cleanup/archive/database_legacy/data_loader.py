#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Partitioned data loader utilities for DuckDB."""

from pathlib import Path
import pandas as pd
import duckdb
import logging

logger = logging.getLogger(__name__)


class PartitionedDataLoader:
    def __init__(self, partitioned_path: str = 'data/partitioned_test'):
        self.path = Path(partitioned_path)
        if not self.path.exists():
            raise ValueError(f"Partitioned path not found: {partitioned_path}")

    def mount_to_duckdb(self, conn: duckdb.DuckDBPyConnection) -> None:
        """Mount partitioned parquets to DuckDB view."""
        try:
            conn.execute(
                """
                CREATE OR REPLACE VIEW partitioned_db AS 
                SELECT * FROM read_parquet(?, hive_partitioning=true)
                """,
                [str(self.path / '**/*.parquet')]
            )
            count = conn.execute("SELECT COUNT(*) FROM partitioned_db").fetchone()[0]
            logger.info(f"Mounted {count} rows from partitioned data")
        except Exception as e:
            logger.error(f"Mount failed: {e}")
            raise

    def load_bars(self, symbols: list, start_date: str, end_date: str, conn: duckdb.DuckDBPyConnection) -> pd.DataFrame:
        """Load bars from mounted partitioned view with basic pruning."""
        if not symbols:
            return pd.DataFrame()
        symbols_str = ', '.join(f"'{s}'" for s in symbols)
        query = f"""
            SELECT timestamp, open, high, low, close, volume, symbol
            FROM partitioned_db
            WHERE symbol IN ({symbols_str})
            AND date BETWEEN '{start_date}' AND '{end_date}'
            ORDER BY symbol, timestamp
        """
        try:
            df = conn.execute(query).df()
            if df.empty:
                logger.warning("No data found in partitioned query")
            # Forward fill and clean
            if not df.empty:
                df = df.sort_values(['symbol', 'timestamp']).ffill().fillna(0)
            return df
        except Exception as e:
            logger.error(f"Query failed: {e}")
            raise