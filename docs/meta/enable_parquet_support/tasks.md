# Task Plan — Enable Parquet Support for Data Loading

## Task 1: Add Parquet conversion helper function
- Goal: Create an internal function to load a single symbol's data from Parquet if available, or convert from CSV and save as Parquet.
- Changes: Add def _load_symbol_data(file_stem: str) -> pd.DataFrame in data_loader.py. Check for .parquet, if not, read .csv, add 'symbol', parse timestamps, save to_parquet, then return df.
- Tests: Add test in tests/test_data_loader.py: test_convert_csv_to_parquet() - mock CSV, verify Parquet created and df matches.
- Commands: python3 -m pytest tests/test_data_loader.py::test_convert_csv_to_parquet -v
- Exit Criteria: Helper function works; test passes; logs show conversion.
- Risks: pyarrow not installed (fallback to CSV without conversion if ImportError).

## Task 2: Update load_data() to use Parquet-aware loading
- Goal: Modify the main load_data() loop to use the new helper for each symbol, filter dates, aggregate prev_data.
- Changes: Replace pd.read_csv with _load_symbol_data(symbol); ensure filtering and aggregation logic remains intact.
- Tests: Update test_load_data() to use a date with sample data; verify prev_agg and today_data shapes match expected.
- Commands: python3 -m pytest tests/test_data_loader.py::test_load_data -v
- Exit Criteria: load_data('2023-01-01') returns correct DataFrames; no errors on missing Parquet.
- Risks: Date filtering breaks on converted df (ensure timestamp parsing consistent).

## Task 3: Test full conversion on all CSV files
- Goal: Add a one-time script or function to convert all 372 CSVs to Parquet.
- Changes: Create a new function convert_all_csv_to_parquet() in data_loader.py; call it if needed (e.g., in __init__ or separately).
- Tests: Manual: Run the function, check ls data/*.parquet | wc -l == 372.
- Commands: python3 -c "from src.core.data_loader import convert_all_csv_to_parquet; convert_all_csv_to_parquet()"
- Exit Criteria: All Parquet files created; sample load from Parquet succeeds.
- Risks: Memory usage on large files (process one-by-one); disk space (Parquet smaller, but confirm).

## Task 4: Verify performance improvement
- Goal: Benchmark load_data() before/after on a sample date.
- Changes: Add timing logs in load_data(); no code changes needed beyond logging.
- Tests: Run load_data twice (once with CSVs only by deleting Parquet, once with); compare times.
- Commands: time python3 -c "from src.core.data_loader import load_data; load_data('2023-01-01')"
- Exit Criteria: Parquet load is faster (log or print times); data integrity preserved.
- Risks: If no improvement, check file sizes or query patterns.

## Task 5: Update create_tables() if needed and integration test
- Goal: Ensure registered views work with Parquet-loaded data.
- Changes: No changes expected; test integration.
- Tests: Add test_create_tables_with_parquet_data(): load data, create tables, query via db_manager.
- Commands: python3 -m pytest tests/test_data_loader.py -v
- Exit Criteria: All tests pass; DuckDB views queryable.
- Risks: Column mismatches (ensure df schema consistent).