# Technical Design — Scanr Framework

## Architecture Context
The Scanr Framework will be implemented as a Python module within the existing src/core/ directory, leveraging DuckDB for efficient querying of historical minute-level stock data stored in Parquet or CSV format. It integrates with the project's data pipeline by dynamically loading data for the specified date and previous day into in-memory DuckDB tables. The framework provides extensible scanner classes for different patterns (breakout, CPR, relative volume), following composition over inheritance. No new dependencies beyond DuckDB and pandas for data loading.

## Data Flow
1. Input: User provides a trading date (str, YYYY-MM-DD). Load previous day's and current day's minute data for all symbols from data/parquet/*.parquet or CSV into DuckDB.
2. Processing: Create temporary tables in DuckDB (e.g., prev_day, today_up_to_0950). Compute metrics (e.g., prev high/low/close for pivots, cumulative vol). Run SQL queries or Python functions to filter stocks matching criteria for each scanner.
3. Output: Return a dictionary {scanner_type: list of symbols} with matching stocks.

## Interfaces
- Function signature: def run_scan(date: str) -> dict[str, list[str]]: Runs all scanners and returns results.
- CLI command: python src/main.py scan --date YYYY-MM-DD (to be added later).
- Internal: class BaseScanner, with subclasses BreakoutScanner, CPRScanner, RelativeVolumeScanner, each with .scan(db_conn, date) method.

## Database Schema
- Table prev_day: symbol STRING, timestamp TIMESTAMP, open DOUBLE, high DOUBLE, low DOUBLE, close DOUBLE, volume DOUBLE (aggregated daily: max(high), min(low), etc.)
- Table today_minute: symbol STRING, timestamp TIMESTAMP, open DOUBLE, high DOUBLE, low DOUBLE, close DOUBLE, volume DOUBLE (filtered to <= 'YYYY-MM-DD 09:50:00')
- No permanent schema changes; use temporary views in DuckDB session.

## Error Handling
- If data for date or prev day missing: Raise ValueError("Data unavailable for {date}").
- Query failures (e.g., invalid timestamp): Log warning and skip symbol.
- Empty results: Return empty list per scanner.

## Observability
- Logs: Use Python logging to record scan start/end, number of stocks scanned, matches found (e.g., "Found 5 breakout stocks").
- Metrics: Time query execution, log avg time per scanner.

## Performance
- Complexity: O(N) per symbol where N is minutes (~50 up to 9:50), but DuckDB parallelizes queries.
- Caching: Reuse DuckDB connection per run; pre-aggregate prev day metrics.