# Test Plan — Scanr Framework

## Test Strategy
- All tests use real historical minute-level data from data/*.csv or parquet files loaded into DuckDB.
- Environment: duckDbData conda env.
- Coverage: Unit for individual functions, integration for data flow, functional for scanners, acceptance for full run_scan against SPEC criteria.
- Execution: pytest with real data; no mocks. Run after each task.
- Sample Data: Use dates like 2024-01-02 for testing, verifying actual files have data for prev day (2024-01-01) and up to 09:50.
- Expected Outcomes: Tests pass only if real queries return expected matches based on criteria (e.g., known breakout stocks).

## Test Types
- Unit Tests: Validate load_data, scanner methods with isolated real data subsets.
- Integration Tests: Full data load + scan execution.
- Functional Tests: End-to-end workflows, e.g., run_scan outputs dict with lists.
- Acceptance Tests: Map to AC-01 to AC-04; e.g., for AC-01, assert breakout list contains specific symbols on test date.

## Test Cases for Task 1: Data Loading
- TC-01: load_data('2024-01-02') loads prev_day and today data into tables with correct row counts (>0).
- TC-02: Filter today to <=09:50:00, assert timestamps comply.
- TC-03: Missing date raises ValueError.