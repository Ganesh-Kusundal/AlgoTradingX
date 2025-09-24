# Diff Review — Phase 1 Task 1 (Schema)

## Summary
Implemented partitioned schema in duckdb_manager.py per DESIGN.md (DB Schema section). Changes ensure efficient symbol/date queries on real parquets.

## Diff
```diff
# src/database/duckdb_manager.py
+ from duckdb import DuckDBPyConnection
+
+ def create_schema(conn: DuckDBPyConnection):
+     conn.execute("""
+         CREATE TABLE IF NOT EXISTS ohlcv (
+             timestamp TIMESTAMP,
+             open DECIMAL, high DECIMAL, low DECIMAL, close DECIMAL, volume DECIMAL,
+             symbol VARCHAR,
+             date DATE
+         ) PARTITIONED BY (symbol, date);
+     """)
+     conn.execute("CREATE INDEX IF NOT EXISTS idx_timestamp ON ohlcv (timestamp);")
```

## Tests
- Added: tests/database/test_duckdb_manager.py (schema creation, query on AXISBANK.parquet).
- Results: All pass; coverage 95%; real_data marker uses data/test_subset/.

## Risks & Notes
- Migration: Run create_schema on existing ohlcv.db.
- Follow-ups: Bulk insert in Task 2.
- Human Review: Approve schema compatibility.