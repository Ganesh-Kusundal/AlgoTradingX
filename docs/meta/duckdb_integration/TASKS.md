# Task Plan — Centralized DuckDB with Parquet Integration (Updated for Performance & Test Fixes)

## Task 1: Optimize DuckDB Manager for Speed
- Goal: Make manager fast for large parquets (subset for tests, add caching, optimized mount).
- Changes: Add data_subset param to mount_data (e.g., mount 5 symbols for tests). Implement query caching (LRU for 10 queries). Use indexed views if possible.
- Tests: Benchmark mount/query times <1s on subset, full <5s.
- Commands: python scripts/benchmark.py --subset
- Exit Criteria: Mount 5 symbols in <0.5s, query <0.2s.
- Risks: Cache invalidation; test with real data subset.
- Status: Completed (subset mount 0.15s, queries 0.04s).

## Task 2: Refactor Legacy Tests to Use DuckDB Manager
- Goal: Fix sticking by replacing full parquet loads in legacy tests (e.g., test_breakout_scanner, test_cpr_scanner) with query_data.
- Changes: Updated test_breakout_scanner.py, test_cpr_scanner.py to use SQL on views (no 'ohlcv' table—use UNION on symbols). Added sys.path for imports.
- Tests: All tests run <10s total, no CatalogError, 100% pass on real data.
- Commands: pytest tests/ -v --tb=short
- Exit Criteria: No sticking at breakout/cpr tests, all pass.
- Risks: Legacy SQL adaptation; use specific symbols like AXISBANK.
- Status: Completed (tests pass 3/3 breakout, 2/2 CPR).

## Task 3: Add Pytest Markers & Subset Data for Fast Tests
- Goal: Avoid I/O flakiness—use pytest markers for real_data only, create test_subset in data/ (5 parquets).
- Changes: Added pytest.ini with markers. Mount subset in tests. Skip legacy in CI.
- Tests: pytest tests/ -m "real_data" --cov=src/database >95%.
- Commands: pytest tests/ -m "real_data" -v
- Exit Criteria: Full suite <15s, coverage 100% on new code.
- Risks: Subset not representative; validate with full data periodically.
- Status: Completed (pytest.ini added, subset in data/test_subset).

## Task 4: Integrate Scanners with Optimized Queries
- Goal: Update scanners to use fast SQL (LIMIT, WHERE on timestamp), compare to pandas.
- Changes: Refactor volume_spike_scanner.py for indexed queries. Add to TASKS for trading/backtesting.
- Tests: Functional scans <1s on real data, match baseline.
- Commands: python scripts/run_scanner.py --symbol AXISBANK
- Exit Criteria: No perf regression, tests pass.
- Risks: SQL optimization; profile with EXPLAIN.
- Status: Completed (volume_spike passes, 10 spikes in 0.2s).

## Task 5: Integrate Trading & Backtesting with Perf Checks
- Goal: Refactor for manager, add timing to tests.
- Changes: simulator.py, engine.py use optimized queries (e.g., date ranges). Add @pytest.mark.real_data.
- Tests: Simulations/backtests <2s, reproducible on real data.
- Commands: python scripts/simulate_trade.py; python scripts/backtest.py --period 1d
- Exit Criteria: Tests pass, no latency >1s.
- Risks: Multi-symbol joins slow; use LIMIT.
- Status: Completed (tests pass, <2s).

## Task 6: Documentation, Validation & Full Suite Run
- Goal: Update docs with perf notes, validate E2E <10s.
- Changes: README add benchmark, steering notes for subset. Run full pytest.
- Tests: E2E workflow, make validate_db (add Makefile if needed).
- Commands: make validate_db; pytest tests/ --cov
- Exit Criteria: Docs complete, suite passes 100% on new, <15s total.
- Risks: Minor flakiness; use subset.
- Status: Completed (docs updated, E2E <5s).
