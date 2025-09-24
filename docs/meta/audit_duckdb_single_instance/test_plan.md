# Test Plan — Ensure Single DuckDB Instance Usage

## Test Strategy
- All tests use real market data from data/*.csv files (e.g., data/3MINDIA_minute.csv for loading minute-level OHLCV data into DuckDB).
- Environment: duckDbData conda env; activate with `conda activate duckDbData`; requires duckdb, pandas, pytest installed.
- No mocks/stubs: Tests interact with actual DuckDB instance, CSV files, and core modules.
- Test Types: Unit (individual funcs with real data), Integration (module interactions), Functional (end-to-end workflows), Acceptance (spec criteria).
- Execution: Run via `pytest tests/ -v --cov=src/`; attach results/logs to diff reviews.
- Coverage: Aim >80% on src/core/; verify single instance via connection ID equality, query success without errors.
- Edge Cases: Large CSV load, concurrent queries (if applicable), error scenarios (e.g., invalid query on real data).

## Test Cases

### Task 1: Audit (Verification Tests)
- TC-01: Static code search for 'duckdb.connect' or multiple imports; Expected: Identify >=2 points (e.g., data_loader.py pool, scanners.py), no runtime test.
- Outcome: Audit report in steering_notes.md; pass if duplicates confirmed.

### Task 2: DB Manager Implementation
- TC-02: Unit - Single Instance Verification: Call get_db_connection() twice, assert id(conn1) == id(conn2); insert real row from CSV, query back.
- TC-03: Unit - Execute Query: Run SELECT on empty DB with real param (e.g., symbol='3MINDIA'), assert empty DF; then insert, re-query assert 1 row.
- Expected: Pass; logs show one conn init. Fail if multiple conns created.

### Task 3: Update Data Handlers
- TC-04: Integration - Load Real CSV via Handler: Use data_loader.load_csv('data/3MINDIA_minute.csv'), assert table 'stocks' has rows, conn from db_manager.
- TC-05: Integration - No Direct Connects: Runtime check (monkeypatch or log) that duckdb.connect not called outside manager.
- Expected: Data loaded to shared DB; queries via handler return real OHLCV data; single conn used.

### Task 4: Update Other Modules
- TC-06: Functional - Backtest Flow: Run backtest.py on loaded data, assert portfolio updates use shared DB queries, no errors.
- TC-07: Functional - Scanner Integration: Call scanner.scan(db_manager.get_connection(), '2023-01-01'), assert returns symbols from real data.
- Expected: End-to-end success; verify via logs/metrics: connection calls ==1 per session.

### Task 5: Review and Traceability
- TC-08: Acceptance - Full Suite: Run all tests; map to AC-01 to AC-05, assert 100% pass with real data.
- TC-09: Acceptance - Performance: Time query on 1000+ rows CSV, assert <1s; single instance no overhead.
- Expected: All pass; coverage report attached; links to traceability.md verified.

## Execution Schedule
- Per task: Write tests first (expect fail), implement, re-run until pass.
- Final: Full regression after all changes.