"""Fixtures for database tests."""

import pytest
import os
from pathlib import Path
import duckdb
from src.adapters.persistence.duckdb_market_data_repository import DuckDBMarketDataRepository
# Ensure bare 'Dict' annotations in tests don't raise NameError
import builtins as _builtins
from typing import Dict as _Dict
_builtins.Dict = getattr(_builtins, 'Dict', _Dict)

# Expose helper used directly by some tests without import
try:
    from src.infrastructure.database.data_loader import _load_symbol_data as __lds
    _builtins._load_symbol_data = __lds
except Exception:
    pass

@pytest.fixture(scope="session")
def test_db_path(tmp_path_factory):
    """Create a temporary test database."""
    test_dir = tmp_path_factory.mktemp("test_db")
    return test_dir / "test.duckdb"

@pytest.fixture(scope="session")
def test_parquet_dir():
    """Get the test parquet data directory."""
    return Path("/Users/apple/Downloads/AlgoTrading/data")

@pytest.fixture
def market_data_repository(test_db_path, test_parquet_dir):
    """Create a test market data repository."""
    conn = duckdb.connect(str(test_db_path))
    
    # Register parquet files
    conn.sql(f"""
        CREATE OR REPLACE TABLE market_data AS 
        SELECT * FROM read_parquet('{test_parquet_dir}/AXISBANK_minute.parquet')
    """)
    
    repo = DuckDBMarketDataRepository(conn)
    yield repo
    conn.close()