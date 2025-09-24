# Test Plan — Optimized Ultra-Fast Database Data Retrieval

## Test Strategy
- All tests use real data loaded from CSV/parquet in data/ (e.g., INFY_minute.csv converted to DuckDB table ohlcv).
- Environment: duckDbData conda env; DuckDB persistent DB at data/duckdb/ohlcv.db.
- Tools: pytest for execution; no mocks/patches; measure timings with time.perf_counter().
- Coverage: >80% for src/core/data_loader.py; run pytest --cov=src/core.
- Execution: Run after each task; attach results/logs to diff_review.md.
- Types: Unit (individual funcs with real deps), Integration (DB interactions), Functional (end-to-end data fetch), Acceptance (map to SPEC ACs).

## Test Cases

### Unit Tests (Task 2: Connection Pool)
- Case: test_pool_acquire_release
  - Setup: Initialize pool with size 5; load real DB.
  - Action: Acquire connection, execute SELECT COUNT(*) FROM ohlcv, release.
  - Expected: Connection acquired without error; query returns real row count (>0); no leaks (pool size unchanged).
- Case: test_pool_exhaustion
  - Action: Acquire more than pool_size connections.
  - Expected: Raises PoolExhaustedError on excess.

### Integration Tests (Task 3: Optimized Queries)
- Case: test_indexed_query
  - Setup: Create index on timestamp for real data.
  - Action: Query WHERE timestamp > '2024-01-01' LIMIT 100.
  - Expected: Returns correct DataFrame with 100 rows; time < baseline non-indexed.
- Case: test_cpr_materialized_view
  - Setup: Create and refresh view on daily aggregated real OHLC.
  - Action: SELECT * FROM cpr_view WHERE symbol='INFY' AND date='2024-01-01'.
  - Expected: Matches manual calculation: pivot = (H+L+C)/3, etc.; accurate floats.

### Functional Tests (Task 4: Benchmarking)
- Case: test_benchmark_script
  - Setup: Run scripts/benchmark_db.py with --query cpr --iterations 10.
  - Action: Execute timed queries on real multi-day data.
  - Expected: Logs show avg time <100ms for CPR; p95 <200ms; improvement over baseline.

### Acceptance Tests (Task 5: Full Integration)
- Case: test_pooled_data_loader (AC-01)
  - Action: Use get_data() with pool for simple fetch (e.g., SBIN 1-day minute data).
  - Expected: DataFrame shape (390, 6); total time (connect + query) < baseline by 50%.
- Case: test_cpr_performance (AC-02)
  - Action: calculate_cpr_optimized('AXISBANK', '2024-01-01').
  - Expected: Completes <100ms; returns dict with pivot, BC, TC matching SQL.
- Case: test_no_regression_existing
  - Action: Run all existing tests/test_data_loader.py.
  - Expected: 100% pass; no timing regressions on real data.
- Case: test_benchmarks_improvement (AC-03)
  - Action: Compare baseline vs optimized benchmarks on complex query set.
  - Expected: >50% faster throughput; logged metrics confirm.

## Expected Outcomes
- All tests pass with real data; no failures due to data unavailability (halt if DB empty).
- Performance assertions: Timings meet AC thresholds using production-like load (e.g., 10 concurrent queries).
- Edge Cases: Empty date range (returns empty DF), invalid symbol (raises error), high load (pool handles).
- Reporting: pytest HTML report; attach to reviews; update traceability with test case links.