# Technical Design — Centralized DuckDB with Parquet Integration

## Architecture Context
The DuckDB manager will be a singleton in src/database/duckdb_manager.py, providing init, mount_data, and query functions. Modules in src/scanners/, src/trading/, and src/backtesting/ will import and use this manager for all data access, replacing direct pandas reads. Tests in tests/ will validate using real parquet files from data/.

## Data Flow
1. Input: Parquet files in data/ (e.g., *_minute.parquet).
2. Processing: DuckDB mounts directory, executes SQL queries (e.g., SELECT for scans, JOINs for backtests).
3. Output: Pandas DataFrames or query results returned to modules.

## Interfaces
- duckdb_manager.py:
  - def init_db(): Returns singleton connection.
  - def mount_data(path: str): Mounts parquet directory.
  - def query_data(sql: str) -> pd.DataFrame: Executes query, returns results.
- Scanners: Replace pd.read_parquet with manager.query_data(f"SELECT * FROM '{symbol}' WHERE ...")
- Trading/Backtesting: Similar replacements for historical loads and simulations.

## Database Schema
- No explicit schema; DuckDB infers from parquet files (e.g., columns: timestamp, open, high, low, close, volume).
- Virtual tables via MOUNT for each parquet.

## Error Handling
- Connection errors: Retry init up to 3 times.
- Query failures: Raise descriptive exceptions with SQL.
- File not found: Log and return empty DF.

## Observability
- Logs: Query execution time, mounted paths via logging module.
- Metrics: Optional query count/latency in future.

## Performance
- O(1) singleton init.
- SQL optimized for scans (e.g., LIMIT, WHERE on indexed columns if possible).
- Caching: None initially; evaluate for frequent queries.
