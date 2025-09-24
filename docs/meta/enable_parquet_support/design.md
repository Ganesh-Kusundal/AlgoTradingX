# Technical Design — Enable Parquet Support for Data Loading

## Architecture Context
The current data loading pipeline in src/core/data_loader.py processes CSV files from the data/ directory to create temporary DuckDB views for backtesting and scanning. This feature extends the loader to prefer Parquet format for better performance, while maintaining backward compatibility with CSV. The change is isolated to data_loader.py and does not affect db_manager.py or other modules. Parquet files will be stored alongside CSVs with the same basename but .parquet extension.

## Data Flow
1. Input: Check for Parquet file (e.g., data/SYMBOL_minute.parquet). If exists, read it using pd.read_parquet(). If not, read CSV with pd.read_csv(), add 'symbol' column from filename, and convert to Parquet using df.to_parquet().
2. Processing: Parse timestamps, filter by prev_date and today up to 09:50, aggregate prev_data to daily OHLCV per symbol. Ensure DataFrames have columns: ['symbol', 'timestamp', 'open', 'high', 'low', 'close', 'volume'].
3. Output: Return (prev_agg, today_data) as before. In create_tables(), register the DataFrames to DuckDB views unchanged.

## Interfaces
- def load_data(date_str: str) -> tuple[pd.DataFrame, pd.DataFrame]: Existing signature unchanged. Internal: prioritize Parquet, fallback to CSV + convert.
- def _convert_if_needed(file_path: Path) -> pd.DataFrame: Internal helper to check/convert and return DataFrame.
- No new public APIs; create_tables() remains the same.

## Database Schema
- No changes. Parquet files are external; DataFrames are registered temporarily to DuckDB views (prev_day, today_minute).
- Existing tables (stocks, securities_master) unaffected.

## Error Handling
- If Parquet read fails (corrupt file), fallback to CSV and re-convert.
- If CSV read or conversion fails (e.g., no pyarrow), log error and raise ValueError as before.
- Handle missing 'date' column or invalid timestamps with existing dropna logic.
- Use try-except around to_parquet() to avoid blocking on conversion errors.

## Observability
- Logs:
  - INFO: "Converting {csv_path} to Parquet..."
  - INFO: "Loaded {symbol} from Parquet: {rows} rows"
  - WARNING: "Fallback to CSV for {symbol} due to Parquet error"
- No new metrics; leverage existing logger.

## Performance
- Complexity: O(n) for conversion (one-time), O(m) for Parquet read where m << n due to columnar access.
- Caching: Parquet acts as cache; no explicit caching needed.
- Expected: 3-10x faster loads for large CSV files (>1MB); reduced I/O with compression (Snappy default).
- Test: Time load_data() before/after on a sample date.