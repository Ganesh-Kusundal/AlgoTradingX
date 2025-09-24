# Task Plan — Hive Partitioning for Data Optimization

## Task 1: Implement Repartition Script
- Goal: Create a script to convert flat parquets to Hive-partitioned structure using real data.
- Changes:
  - Add `scripts/repartition_data.py`: Read flat parquets (e.g., `data/AXISBANK_minute.parquet`), extract symbol from filename, group by date (pd.to_datetime(timestamp).dt.date), write to `data/partitioned/symbol=<symbol>/date=<YYYY-MM-DD>/*.parquet` with pyarrow.dataset.write_dataset (preserve schema).
  - Handle multiple symbols via CLI arg (default top 10: AXISBANK, HDFCBANK, etc.); dry-run flag to validate without writing.
  - Integrate pyarrow (already in requirements.txt); no new deps.
- Tests:
  - Unit: `tests/scripts/test_repartition.py` - Mock small DF (real subset: read 100 rows from AXISBANK), assert output dir structure and row count match.
  - Integration: Run on real `data/AXISBANK_minute.parquet` subset (first 1k rows), verify `data/partitioned/symbol=AXISBANK/date=...` exists, counts match via duckdb `SELECT COUNT(*)`.
- Commands:
  - `python scripts/repartition_data.py --symbols AXISBANK --output data/partitioned --dry-run` (validate).
  - `make repartition` (add to Makefile: activate venv, run script on all symbols).
- Exit Criteria:
  - Script runs without errors on real data; partitioned dirs created for test symbol; row counts validated.
- Risks:
  - Large file I/O: Limit to subsets initially; monitor memory (pandas chunking if >1GB).

## Task 2: Update Data Loader for Partitioned Support
- Goal: Modify loaders to mount and query partitioned parquets in DuckDB.
- Changes:
  - `src/database/data_loader.py`: Add `mount_partitioned(path)` using `conn.execute("ATTACH '{}') AS partitioned (FORMAT PARQUET, PARTITION_BY (symbol, date))".format(path))`.
  - Fallback: Check if `data/partitioned/` exists; else mount flat `data/*.parquet`.
  - Add `load_partitioned_bars(symbols, start_date, end_date)`: `pd.read_gbq("SELECT * FROM partitioned WHERE symbol IN ({}) AND date BETWEEN '{}' AND '{}' ORDER BY timestamp", conn=duckdb.connect())` (use params for safety).
  - Update validation (Ch. 8.5): Apply forward-fill NaNs, outlier logging on loaded DF.
- Tests:
  - Unit: `tests/database/test_data_loader_partitioned.py` - Mock mount, assert ATTACH SQL; test fallback.
  - Integration: Real mount on test-partitioned data, assert query prunes (e.g., WHERE date='invalid' returns empty fast, verified by timeit).
- Commands:
  - `python -c "from src.database.data_loader import mount_partitioned; mount_partitioned('data/partitioned')"` (interactive test).
  - `pytest tests/database/ -m real_data -v` (update existing tests to optional partitioned).
- Exit Criteria:
  - Loader detects/mounts partitioned; queries 2x faster on real AXISBANK date range vs. full scan.
- Risks:
  - DuckDB version compatibility: Test with duckdb==1.1.0; if partition_by fails, fallback to manual filtering.

## Task 3: Integrate Partitioned Data in Backtesting Engine
- Goal: Update backtesting to use partitioned loaders by default.
- Changes:
  - `src/backtesting/engine.py`: In `__init__`, set `self.data_handler = PartitionedDataHandler(symbols, events_queue, start_date, end_date)` (subclass DataHandler ABC, uses db_manager.get_bars_partitioned).
  - Update event generation: `update_bars()` calls partitioned query instead of full load.
  - CLI flag `--use-partitioned` (default True); log "Using partitioned data" or fallback.
  - Ensure no lookahead: Timestamps still sequential from query ORDER BY.
- Tests:
  - Integration: `tests/integration/test_backtest_partitioned.py` - Run mini-backtest on real partitioned AXISBANK (1 day), assert same signals/equity as flat, but faster load.
  - Functional: End-to-end with MA strategy, verify metrics match (Sharpe, etc.).
- Commands:
  - `python -m src.backtesting.engine --symbols AXISBANK --start 2023-01-01 --end 2023-01-02 --use-partitioned` (time the run).
  - `make bench` (update to include partitioned timing).
- Exit Criteria:
  - Backtest runs with partitioned data; performance gain >30% on multi-symbol runs; same outputs as flat.
- Risks:
  - Query errors on large dates: Limit end_date - start_date <1 year initially; add pagination if needed.

## Task 4: Update Strategies, Scripts, and Tests for Partitioned Data
- Goal: Adopt partitioned loading project-wide.
- Changes:
  - Strategies (`src/strategies/moving_average.py`, etc.): Update `calculate_signals` to accept partitioned bars DF.
  - Scripts (`run_scanners.py`, `benchmark.py`): Replace flat reads with `data_loader.load_partitioned_bars`.
  - Tests: Add `-m partitioned_data` marker; update `test_strategy.py`, `test_end_to_end.py` to use partitioned subsets (e.g., mock date filter).
  - Dashboard (`src/dashboard.py`): Add toggle for data source, display partition stats.
  - Requirements: Ensure pyarrow 17.0.0 supports dataset write/read.
- Tests:
  - Unit/Integration: For each updated file, add tests with real partitioned data (e.g., volume_spike on AXISBANK partition).
  - Comprehensive: `pytest tests/ -m 'real_data or partitioned_data' --cov=100`.
- Commands:
  - `python scripts/run_scanners.py --symbol AXISBANK --date 2023-01-01` (uses partitioned).
  - `streamlit run src/dashboard.py` (verify load metrics).
- Exit Criteria:
  - All components load partitioned by default; tests pass 100% coverage; no regressions on real data.
- Risks:
  - Breaking changes: Run full test suite pre/post; gradual rollout via flags.

## Task 5: Performance Validation and Documentation
- Goal: Benchmark, document, and finalize integration.
- Changes:
  - Extend `scripts/benchmark.py`: Time flat vs. partitioned queries (e.g., 10 runs on AXISBANK 1-week data).
  - Update README.md: Add section on partitioned data setup (`make repartition_all`), usage.
  - Update copilot-instructions.md: Note partitioned data handling in Data Handling section.
  - Full repartition: Run on all symbols in `data/` (batch script).
- Tests:
  - Acceptance: `tests/acceptance/test_partitioned_perf.py` - Assert query time < threshold (e.g., 5s for 100k rows).
- Commands:
  - `make validate_partitioned` (new: repartition top symbols, run benchmarks, pytest).
  - `pytest tests/comprehensive/ -v`.
- Exit Criteria:
  - Benchmarks show speedup; docs updated; full project runs with partitioned data.
- Risks:
  - Storage bloat: Partitioned ~1.1x size due to metadata; monitor disk; compress if needed (snappy default).