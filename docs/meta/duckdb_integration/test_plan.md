# Test Plan — Centralized DuckDB with Parquet Integration

## Test Strategy
- Use real parquet files from data/ (e.g., ADANIPORTS_minute.parquet for unit, AXISBANK for integration).
- No mocks; all tests interact with actual DuckDB instance.
- Coverage: 100% for manager; 80%+ for integrations.
- Environment: Local workspace with activated venv.

## Test Cases

### Unit Tests (tests/database/test_duckdb_manager.py)
- TC-01: init_db() creates singleton connection. Expected: Single instance on multiple calls.
- TC-02: mount_data('data/') succeeds. Expected: Virtual tables for parquets visible.
- TC-03: query_data('SELECT * FROM "ADANIPORTS_minute" LIMIT 10') returns DF. Expected: Shape (10, columns), no errors.
- TC-04: Invalid SQL raises exception. Expected: Descriptive error.

### Integration Tests (tests/integration/test_scanners.py, etc.)
- TC-05: Scanner volume_spike on AXISBANK via DuckDB matches pandas. Expected: Identical signals.
- TC-06: Trading fetch_historical via DuckDB loads correct period. Expected: DF matches file content.
- TC-07: Backtest load_multi_symbols queries multiple parquets. Expected: Joined DF correct.

### Functional Tests (tests/functional/test_workflow.py)
- TC-08: End-to-end: Scan generates signals, backtest uses them, trade sim executes. Expected: No failures, logs signals/trades.

### Acceptance Tests
- TC-09: Full backtest on 1-week data passes. Expected: Metrics computed, plots if applicable.

## Expected Outcomes
- All tests pass with pytest.
- Logs show query times <5s.
- Coverage report attached to diff reviews.
