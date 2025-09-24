# Steering Notes

## Coding Conventions
- snake_case for vars, PascalCase for classes.

## Tech Choices
- DB: DuckDB (enforce single shared instance via db_manager.py to replace multiple connects/pools).
- Broker: Dhan API v2

## Do / Don’t
- Prefer composition
- Do not hardcode secrets

## Glossary
- Signal = buy/sell trigger
- Zone = supply-demand region

## Open Decisions
- [ ] Migrate data_handler_sqlite.py to DuckDB fully?

## Audit Summary (Task 1 Findings)
- DuckDB imports and usages found in: src/core/scanners.py (import duckdb; db_conn type hints in BaseScanner.scan, used in BreakoutScanner and CPRScanner).
- src/core/data_loader.py (import duckdb; duckdb.connect(db_path) in connection pool (creates multiple conns); create_tables(db_conn: duckdb.DuckDBPyConnection)).
- Potential other files (e.g., data_handler.py may have more; truncated results suggest 7 total matches). Confirms multiple instance issue (pools, separate imports). No mocks; future tests use real CSVs like data/3MINDIA_minute.csv.