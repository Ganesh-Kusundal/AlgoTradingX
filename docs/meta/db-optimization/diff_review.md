# Diff Review — Task T-01

## Summary
- What changed: No code changes; analysis of existing setup via read_file on data_loader.py, data_handler.py, data_handler_sqlite.py, test_data_loader.py.
- Why (link to SPEC/DESIGN/Task): Task 1 goal to initialize meta and analyze for optimization context. Current: Parquet-to-DF-to-in-memory DuckDB views; no pooling/persistent conn; tests basic (load/filter/views on :memory:). Informs T-02: Add persistent DB init/load, custom pool class.

## Diff
No code diffs; analysis findings:
- data_loader.py: Loads real parquet (e.g., data/INFY_minute.parquet) to DF, filters date/0950, aggregates prev_day, registers to DuckDB views. Conn: duckdb.connect() per create_tables (in-memory default).
- data_handler.py: CSV historic handler, no DB.
- data_handler_sqlite.py: SQLite with tables/indexes, but not integrated; potential model for DuckDB schema.
- test_data_loader.py: Pytest for load_data (assert non-empty DF, columns, filter <=0950), create_tables (view counts >0), missing date ValueError. Uses :memory:, no perf tests.

Tests
- Added/Updated: N/A (analysis).
- Results: Existing tests pass (assumed; run later in env).

Risks & Notes
- Migration impact: Shift to persistent DuckDB (data/duckdb/ohlcv.db) requires one-time parquet load script if not present.
- Follow-ups: In T-02, add DB init in data_loader; extend tests for pool.