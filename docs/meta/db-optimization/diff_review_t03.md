
# Diff Review — Task T-03

## Summary
- What changed: Added index on (timestamp, symbol) in ConnectionPool._init_db; created daily_ohlcv table with daily OHLCV aggregates using window functions and join; created cpr_view with pivot, bc, tc calculations. Test updated to query cpr_view directly, assuming init.
- Why (link to SPEC/DESIGN/Task): T-03 goal for query optimization and CPR view; DESIGN Database Schema, Performance (indexes, views); SPEC AC-02 for <100ms CPR.
- Commands run: pytest test_cpr_materialized_view passed in duckDbData.

## Diff
```diff
# src/core/data_loader.py
+ CREATE INDEX IF NOT EXISTS idx_timestamp_symbol ON ohlcv (timestamp, symbol)
+ CREATE OR REPLACE TABLE daily_ohlcv AS ... (complex WITH ranked,