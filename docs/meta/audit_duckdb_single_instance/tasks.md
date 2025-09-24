# Task Plan — Ensure Single DuckDB Instance Usage

## Task 1: Audit Existing Codebase for DuckDB Connection Instances
- Goal: Identify all locations where DuckDB connections are created or used to confirm multiple instances.
- Changes: None (read-only audit).
- Tests: N/A (manual review, but script a simple query count test later).
- Commands: 
  - conda activate duckDbData
  - Use search_files or read_file on src/core/*.py for "duckdb.connect" or "import duckdb".
  - python -c "import duckdb; print(duckdb.__version__)" to verify env.
- Exit Criteria: Documented list of all connection points in a note; confirm >1 instance exists (e.g., in data_handler.py and data_handler_sqlite.py).
- Risks: Incomplete search missing imports; mitigate by recursive search in src/.

## Task 2: Implement Centralized DuckDB Connection Manager
- Goal: Create a new module for singleton DB connection to enforce single instance.
- Changes: Write src/core/db_manager.py with get_connection(), execute_query(), close_connection() using singleton pattern (module-level var).
- Tests: Unit test: Write test_db_manager.py to verify connection() returns same instance (id(conn) same), uses real DB file ./trading.db, insert/query sample real data from data/3MINDIA_minute.csv.
- Commands: 
  - conda activate duckDbData
  - pytest tests/test_db_manager.py -v (expect fail first, then pass after impl).
- Exit Criteria: Tests pass showing single instance; connection handles real CSV load without errors.
- Risks: DuckDB version mismatch; ensure env has duckdb installed.

## Task 3: Update Data Handler Modules to Use Shared Instance
- Goal: Refactor data_handler.py, data_handler_sqlite.py, data_loader.py to import and use db_manager instead of direct connects.
- Changes: Replace duckdb.connect calls with db_manager.get_connection(); remove sqlite if conflicting, migrate to DuckDB.
- Tests: Integration test: Load real CSV (e.g., data/AAPL_minute.csv? Wait, use existing like 3MINDIA), query via handler, verify data in shared DB.
- Commands: 
  - conda activate duckDbData
  - pytest tests/test_data_handler.py -v
  - python src/cli.py load-data --file data/3MINDIA_minute.csv (if CLI supports, else manual).
- Exit Criteria: Handlers use shared conn; queries return expected real data; no direct connects remain.
- Risks: Breaking existing SQLite-dependent code; add migration task if needed, test with real data flow.

## Task 4: Update Other Core Modules and Add Verification Tests
- Goal: Ensure backtest.py, portfolio.py, scanners.py use updated handlers; add end-to-end test for single instance.
- Changes: Propagate changes to dependent modules; add logging to track connection usage.
- Tests: Functional test: Run full backtest on real data subset, assert len(active_connections) == 1; acceptance test mapping to spec criteria.
- Commands: 
  - conda activate duckDbData
  - pytest tests/test_backtest.py -v
  - python src/core/backtest.py --symbol 3MINDIA --data-dir data/
- Exit Criteria: All core modules integrated; tests pass with real data, verifying single DB usage across workflow.
- Risks: Performance regression on large CSVs; monitor query times, use DuckDB optimizations.

## Task 5: Prepare Diff Review and Update Traceability
- Goal: Compile changes for review, update steering notes and traceability.
- Changes: Generate diffs for all modified files; create test_plan.md.
- Tests: Run full test suite; attach results.
- Commands: 
  - conda activate duckDbData
  - pytest --cov=src/ tests/ -v
  - git diff > diff_review_temp (manual).
- Exit Criteria: Diff review ready; traceability matrix links stories to tasks/tests; steering notes updated with DB choice reaffirmation.
- Risks: Human approval delay; ensure reversible diffs.