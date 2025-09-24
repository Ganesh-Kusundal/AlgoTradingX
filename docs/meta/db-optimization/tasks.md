# Task Plan — Optimized Ultra-Fast Database Data Retrieval

## Task 1: Initialize Meta Files and Analyze Existing Setup
- Goal: Set up steering notes, traceability matrix, and test plan; analyze existing code and tests for data access.
- Changes: Create steering_notes.md, traceability.md, test_plan.md; use search_files and read_file to inspect src/core/data_loader.py and tests/test_data_loader.py.
- Tests: N/A (analysis task).
- Commands: conda activate duckDbData; list_files data/duckdb/; search_files for "query" or "connect" in src/core/.
- Exit Criteria: Meta files created; report on current connection handling and existing tests related to data loading.
- Risks: No existing DuckDB setup; real data availability.

## Task 2: Implement Connection Pool Manager
- Goal: Add a connection pool to handle multiple DuckDB connections efficiently.
- Changes: Update src/core/data_loader.py to include a Pool class (using queue or concurrent.futures for pooling); add get_pooled_connection() method.
- Tests: Write integration test in tests/test_data_loader.py: create pool, acquire/release connections, execute simple SELECT on real ohlcv table, assert DataFrame shape.
- Commands: conda activate duckDbData; python -c "import duckdb; con = duckdb.connect('data/duckdb/ohlcv.db'); print(con.execute('SELECT * FROM ohlcv LIMIT 1').fetchdf())" to verify DB access.
- Exit Criteria: Tests pass with real data; pool reduces connection time in benchmark (simple query).
- Risks: DuckDB connection semantics (in-memory vs persistent); concurrency issues in tests.

## Task 3: Optimize Queries and Add CPR Materialized View
- Goal: Enhance query performance with indexes and pre-computed views for complex ops like CPR.
- Changes: Add SQL scripts to create INDEX on timestamp/symbol in data_loader init; CREATE MATERIALIZED VIEW for CPR (pivot = (H+L+C)/3, BC = (H+L)/2, TC = (P + BC)/2); update get_data() to use views where applicable.
- Tests: Unit test for CPR calculation: input real OHLC row, assert pivot/BC/TC values; integration test: query view, compare to manual calc on real daily aggregates.
- Commands: duckdb data/duckdb/ohlcv.db -c "CREATE INDEX IF NOT EXISTS idx_timestamp ON ohlcv(timestamp);"; time duckdb query for CPR baseline vs optimized.
- Exit Criteria: Query time for CPR on 1-day data <100ms; tests validate accuracy with real data from e.g., INFY_minute.csv loaded.
- Risks: Materialized view refresh overhead; data partitioning needed for large symbols.

## Task 4: Integrate Benchmarking for Complex Queries
- Goal: Add benchmarking to measure and log performance of pooled/optimized queries.
- Changes: Create scripts/benchmark_db.py with functions to run timed queries (simple SELECT, CPR calc) using pool; log to file or console (p50/p95 times).
- Tests: Test benchmark script: run it, assert logs contain timings; compare baseline (no pool/index) vs new.
- Commands: python scripts/benchmark_db.py --iterations 100 --query cpr --symbol SBIN --date_range "2024-01-01 to 2024-01-31".
- Exit Criteria: Benchmarks show >50% improvement in query times with real multi-symbol data; results documented in diff review.
- Risks: Benchmark variability due to system load; ensure real data volume (e.g., load multiple CSV to DB if needed).

## Task 5: Update Existing Tests and Add Acceptance Tests
- Goal: Extend existing tests to cover new pool and optimizations; ensure full coverage with real data.
- Changes: Enhance tests/test_data_loader.py: add parametrized tests for pooled queries, CPR validation; add acceptance tests mapping to ACs (e.g., timing assertions).
- Tests: Run pytest tests/test_data_loader.py -v; coverage >80% for data_loader module; all pass with real DB.
- Commands: conda activate duckDbData; pytest tests/ -s --tb=short; if no DB load script, create temp one to INSERT real CSV data.
- Exit Criteria: Existing tests unchanged and pass; new tests validate performance/no regressions using actual data from data/*.csv.
- Risks: Test flakiness with real DB state; dependency on data freshness.

## Task 6: Prepare Diff Review and Traceability Update
- Goal: Compile changes for review, update traceability.
- Changes: Generate diff_review.md for all tasks; update traceability.md with links to tests/commits.
- Tests: N/A (review task).
- Commands: git diff for changes; pytest all to confirm.
- Exit Criteria: Diff review ready; traceability links US/AC to tasks/tests.
- Risks: Human approval delay; integration conflicts with other modules.