#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Compatibility shim for database manager functions.
Uses the new DuckDB adapter implementation.
"""

from ..adapters.data.duckdb_adapter import DuckDBMarketDataAdapter

# Global adapter instance
_adapter = None

def _get_adapter():
    """Get or create DuckDB adapter instance."""
    global _adapter
    if _adapter is None:
        _adapter = DuckDBMarketDataAdapter()
    return _adapter

def init_db():
    """Initialize database connection (compatibility function)."""
    adapter = _get_adapter()
    return adapter._get_connection()

def mount_data(path: str = None, subset_symbols: list = None, create_ohlcv: bool = False):
    """Mount market data from Parquet files (compatibility function)."""
    adapter = _get_adapter()
    if path is None:
        path = "/Users/apple/Downloads/AlgoTrading/data"

    # For compatibility, we'll use the DuckDB adapter's load method
    return adapter.load_from_parquet_files(path)

def query_data(sql: str):
    """Execute SQL query (compatibility function)."""
    adapter = _get_adapter()
    conn = adapter._get_connection()

    # Convert pandas DataFrame to dict for compatibility
    import pandas as pd
    try:
        result = conn.execute(sql).fetchdf()
        return result
    except Exception as e:
        raise

__all__ = [
    'init_db',
    'mount_data',
    'query_data',
]
