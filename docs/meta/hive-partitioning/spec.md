# Feature Specification — Hive Partitioning for Data Optimization

## Problem Statement
The current flat parquet files in `data/` cause slower query performance in DuckDB as the dataset grows, especially for time-range or symbol-specific queries in backtesting and strategy execution. Implementing Hive-style partitioning by symbol and date will enable DuckDB to prune irrelevant partitions, speeding up data handling across the project.

## Scope
- In Scope:
  - Repartition existing minute-level parquet files by symbol (e.g., AXISBANK) and date (YYYY-MM-DD) into a Hive-compatible directory structure under `data/partitioned/`.
  - Update `src/database/data_loader.py` and `src/database/db_manager.py` to detect and load partitioned parquets into DuckDB, leveraging partition pruning.
  - Integrate partitioned data loading in `src/backtesting/engine.py`, `src/strategies/*`, and `scripts/*` (e.g., run_scanners.py, benchmark.py).
  - Update tests in `tests/database/`, `tests/integration/`, and `tests/functional/` to use partitioned data with real parquets (e.g., AXISBANK_minute.parquet subset).
  - Performance validation: Ensure query times improve (e.g., <50% for symbol-specific loads) using real data.
  - Maintain backward compatibility: Fallback to flat files if partitioned not found.
- Out of Scope:
  - Live data ingestion or external API fetches (use only existing `data/` parquets).
  - Full data migration script for production; focus on development workflow.
  - Partitioning by other keys (e.g., time of day); limit to symbol and date.

## User Personas
- **Algorithmic Trader/Developer**: Needs faster backtesting and strategy prototyping on large historical data without performance bottlenecks.
- **Data Engineer**: Requires efficient data loading and querying in DuckDB for analysis and validation.

## User Stories
- As a Developer, I want to repartition the `data/` parquets into Hive format, so that DuckDB can query faster by skipping irrelevant partitions.
- As a Trader, I want the backtesting engine to automatically use partitioned data, so that simulations on specific symbols/dates run quicker without code changes.
- As a Tester, I want integration tests to load real partitioned data, so that end-to-end workflows validate performance gains with actual minute bars.

## Acceptance Criteria
- Given a flat parquet (e.g., `data/AXISBANK_minute.parquet`), when running a repartition script, then a `data/partitioned/symbol=AXISBANK/date=YYYY-MM-DD/*.parquet` structure is created with all rows preserved (row count match via DuckDB query).
- Given partitioned data, when loading via updated `data_loader.py`, then DuckDB mounts it with partition awareness (e.g., `SELECT * FROM 'data/partitioned' WHERE symbol='AXISBANK' AND date='2023-01-01'` prunes correctly, verified by EXPLAIN PLAN).
- Given a backtest run (e.g., `python -m src.backtesting.engine --symbols AXISBANK`), then it uses partitioned data by default, and query time is reduced (benchmark before/after with `make bench`).
- Given tests with `-m real_data`, when run on partitioned setup, then they pass with 100% coverage and no lookahead bias, using real subsets (e.g., 1-day data for AXISBANK).
- Given missing partitions, when loading, then fallback to flat files without errors, logged appropriately.

## Constraints
- Performance: Repartitioning for top 10 symbols (e.g., AXISBANK, HDFCBANK) <5min per file; queries on 1M+ rows <10s.
- Compliance: No data loss or alteration; validate schemas (timestamp, open, high, low, close, volume); follow project rules (no mocks, real data only, test-first).
- Environment: Run in `duckDbData` venv; use pyarrow for partitioning, DuckDB for validation.
- Storage: Partitioned data in `data/partitioned/`; keep originals in `data/` for fallback.