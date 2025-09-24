# Technical Design — Optimized Ultra-Fast Database Data Retrieval

## Architecture Context
This feature enhances the existing data access layer in src/core/data_loader.py and related handlers (e.g., data_handler.py) by introducing connection pooling and query optimization for DuckDB, the primary database for storing parquet-converted trading data in data/duckdb/. It fits into the algo trading system's core by providing faster data feeds to strategies (e.g., ma_crossover.py) and backtesting (backtest.py), reducing latency in event-driven execution (event.py). No changes to schema; leverages existing tables with OHLCV data.

## Data Flow
1. Input: Strategy or backtest requests data (e.g., symbol, timeframe, date range) via data_loader.get_data() interface.
2. Processing: Pool manager acquires connection, executes optimized SQL (e.g., with indexes, materialized views for CPR), applies filters/pivots in SQL where possible to minimize data transfer.
3. Output: Pandas DataFrame or numpy array returned to caller, with metadata on execution time.

## Interfaces
- Function signatures:
  - def get_connection_pool(pool_size: int = 10) -> ConnectionPool: Returns a pooled connection manager.
  - def execute_query_with_pool(query: str, params: dict = None) -> pd.DataFrame: Executes query using pooled connection, with timing.
  - def calculate_cpr_optimized(symbol: str, date: str) -> dict: Computes CPR using pre-optimized SQL view.
- API endpoints: N/A (internal library).
- CLI commands: python -m scripts/benchmark_queries.py --query cpr --symbol INFY --date 2023-01-01 (for benchmarking).

## Database Schema
- Existing DuckDB tables (in data/duckdb/ohlcv.db or similar):
  - Table ohlcv: columns (symbol STRING, timestamp TIMESTAMP, open DOUBLE, high DOUBLE, low DOUBLE, close DOUBLE, volume BIGINT) + constraints (PRIMARY KEY (symbol, timestamp), INDEX on timestamp, PARTITION BY symbol).
- Additions: CREATE MATERIALIZED VIEW cpr_view AS SELECT symbol, date, (high + low + close)/3 AS pivot, ... FROM ohlcv GROUP BY ...; REFRESH for updates.

## Error Handling
- Connection pool exhaustion: Raise PoolExhaustedError, fallback to single connection.
- Query timeouts: Set query timeout to 5s, catch and log with retry (up to 3).
- Data integrity: Validate returned DataFrame shape against expected (e.g., non-empty for valid dates), raise DataValidationError if corrupted.
- DuckDB errors: Catch duckdb.Error, log query and params, re-raise with context.

## Observability
- Logs: Use logging module to record query start/end times, pool usage (acquire/release), errors at INFO/WARNING/ERROR levels.
- Metrics: Integrate with simple Prometheus or just log percentiles (p50, p95 query times) during benchmarks.

## Performance
- Complexity: O(1) connection acquire via pool, O(log N) queries with indexes.
- Caching: Use DuckDB's in-memory caching; add lru_cache for frequent small queries (e.g., recent CPR).
- Benchmarking: Use time.perf_counter() for timings; target <50ms connect, <100ms complex query (CPR on 390 rows/day); compare baseline vs optimized using real data from data/AAVAS_minute.csv loaded into DuckDB.