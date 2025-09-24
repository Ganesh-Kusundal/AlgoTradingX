# Technical Design — Ensure Single DuckDB Instance Usage

## Architecture Context
The algo trading system uses DuckDB as the primary database for storing and querying minute-level market data from CSV files (e.g., data/*.csv). Currently, modules like data_handler.py and data_handler_sqlite.py may create separate connections, leading to potential inconsistencies. This design introduces a centralized DuckDB connection manager to ensure a single, shared instance across all components (data_loader, data_cleaner, backtest, portfolio, scanners). The manager will handle connection initialization, query execution, and cleanup, integrating seamlessly with the existing core modules without altering the overall event-driven architecture.

## Data Flow
1. Input: Real CSV files from data/ directory are loaded via data_loader.py, parsed, and inserted into DuckDB tables (e.g., stocks table with columns: symbol, timestamp, open, high, low, close, volume).
2. Processing: All queries (e.g., fetching historical data for backtests, scanning for signals) route through the shared DuckDB instance. The connection manager lazy-initializes the DB file (e.g., ./trading.db) and executes SQL operations atomically.
3. Output: Query results (e.g., Pandas DataFrames or raw data) are returned to calling modules like portfolio.py or scanners.py for further processing, ensuring consistent data state.

## Interfaces
- Function signatures:
  - def get_db_connection() -> duckdb.DuckDBPyConnection: Returns the shared connection instance.
  - def execute_query(query: str, params: tuple = ()) -> pd.DataFrame: Executes SQL query on shared connection, returns results as DataFrame.
  - def close_connection(): Closes the shared connection on shutdown.
- API endpoints: N/A (internal CLI-based system).
- CLI commands: Existing cli.py commands (e.g., backtest, scan) will implicitly use the shared DB via updated core modules.

## Database Schema
- Table stocks: 
  - symbol VARCHAR PRIMARY KEY,
  - timestamp TIMESTAMP,
  - open DOUBLE,
  - high DOUBLE,
  - low DOUBLE,
  - close DOUBLE,
  - volume BIGINT,
  - Constraints: UNIQUE(symbol, timestamp), NOT NULL for price/volume fields.
- Additional tables as needed (e.g., portfolio holdings, signals), but focus on unifying data storage to single DB file.

## Error Handling
- Connection errors (e.g., DB locked): Retry once with exponential backoff; fallback to logging error and raising custom DBError.
- Query failures (e.g., syntax, data type mismatch): Catch duckdb.Error, log with traceback, and re-raise for caller handling.
- No real data available: Halt with clarification request per rules (no mocks).
- Cleanup: Ensure connection closes on script exit via atexit.register.

## Observability
- Logs: Use logging module to track connection init/close, query execution times, and errors (e.g., "DB connection established", "Query executed in X ms").
- Metrics: Log number of queries per session; monitor connection reuse to verify single instance (e.g., counter for get_db_connection calls).

## Performance
- Complexity: O(1) for connection access (singleton pattern); queries remain as-is.
- Caching: Leverage DuckDB's in-memory capabilities; no additional caching needed for single instance, but ensure persistent DB file for data retention across runs.