# Task Plan — Scanr Framework

## Task 1: Setup DuckDB Connection and Data Loading
- Goal: Establish DuckDB integration to load and query minute-level stock data for previous day and current day up to 09:50 AM.
- Changes: Create src/core/data_loader.py with functions load_data(date), create_tables(db_conn, prev_data, today_data).
- Tests: Unit tests for loading CSVs/Parquets into DuckDB, verifying schema and row counts using real data from e.g., 2023-01-01.
- Commands: conda activate duckDbData && python -m pytest tests/test_data_loader.py
- Exit Criteria: Tests pass, data loaded correctly for sample date, DuckDB views created.
- Risks: Missing data files; large file loading performance.

## Task 2: Implement BaseScanner Class
- Goal: Create extensible base class for all scanners.
- Changes: Add class BaseScanner in src/core/scanners.py with abstract .scan(db_conn, date) method returning list[str].
- Tests: Integration test ensuring subclass instantiation and method call.
- Commands: conda activate duckDbData && python -m pytest tests/test_scanners.py
- Exit Criteria: Base class defined, test passes.
- Risks: Python typing issues.

## Task 3: Implement BreakoutScanner
- Goal: Scanner for stocks breaking out above previous day's high up to 09:50.
- Changes: Subclass BreakoutScanner implementing scan: Query prev_day max(high), today max(high) > prev_high.
- Tests: Functional tests with real data, e.g., verify known breakout stock on specific date.
- Commands: conda activate duckDbData && python -m pytest tests/test_breakout_scanner.py
- Exit Criteria: Scanner identifies correct stocks, tests pass with real data.
- Risks: Timestamp parsing errors.

## Task 4: Implement CPRScanner
- Goal: Scanner for stocks interacting with Central Pivot Range up to 09:50.
- Changes: Subclass CPRScanner: Compute pivot=(H+L+C)/3, TC=(H+L)/2, BC=TC+(H-L) from prev_day; check if today's high/low/close within/breaks bands.
- Tests: Acceptance tests mapping to criteria, using real prev day data.
- Commands: conda activate duckDbData && python -m pytest tests/test_cpr_scanner.py
- Exit Criteria: Correctly flags CPR stocks, tests pass.
- Risks: Calculation edge cases (e.g., flat days).

## Task 5: Implement RelativeVolumeScanner
- Goal: Scanner for stocks with relative volume >2x average in first 50 minutes.
- Changes: Subclass RelativeVolumeScanner: Compute avg_vol (historical or prev sessions), cum_vol up to 09:50 / (50 * avg_vol per min) >2.
- Tests: Unit/integration tests with volume data, verify threshold.
- Commands: conda activate duckDbData && python -m pytest tests/test_relative_volume_scanner.py
- Exit Criteria: Identifies high vol stocks, tests pass.
- Risks: Avg vol baseline definition.

## Task 6: Integrate Scanners and Create run_scan Function
- Goal: Orchestrate all scanners in a single run.
- Changes: In src/core/scanr.py: def run_scan(date): load data, instantiate scanners, return {type: results}.
- Tests: End-to-end test running full scan on sample date, validate output dict.
- Commands: conda activate duckDbData && python -m pytest tests/test_scanr.py
- Exit Criteria: Full scan works, returns categorized stocks.
- Risks: Connection management.

## Task 7: Add CLI and Comprehensive Testing
- Goal: Expose via CLI and ensure all tests cover acceptance criteria.
- Changes: Update src/main.py with scan command using argparse; create .meta/scanr-framework/test_plan.md.
- Tests: Acceptance tests for CLI, full suite.
- Commands: conda activate duckDbData && python src/main.py scan --date 2023-01-01; pytest all.
- Exit Criteria: CLI runs, outputs results; test_plan.md complete; all tests pass.
- Risks: Argparse errors.