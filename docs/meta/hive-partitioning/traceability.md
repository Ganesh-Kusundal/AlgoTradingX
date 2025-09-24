# Traceability Matrix

| User Story | Acceptance Criteria | Design Element | Task ID | Test Case | Commit |
|------------|----------------------|----------------|---------|-----------|--------|
| US-01: Repartition parquets | AC-01: Structure created, rows preserved | Data Flow 1 (Input), repartition_data.py | T-01 | test_repartition_row_count | |
| US-01 | AC-01: Validation via DuckDB | Interfaces: repartition_data.py | T-01 | test_repartition_validation | |
| US-02: Backtesting uses partitioned | AC-03: Auto-detect, faster load | Data Flow 2 (Processing), engine.py | T-03 | test_backtest_partitioned_speed | |
| US-02 | AC-03: Same outputs as flat | Error Handling (Fallback) | T-03 | test_backtest_equivalence | |
| US-03: Tests use partitioned | AC-04: Pass with 100% coverage | Observability (Monitoring) | T-04 | test_strategy_partitioned | |
| US-03 | AC-04: No lookahead bias | Performance (Complexity) | T-04 | test_end_to_end_partitioned | |
| All | AC-05: Fallback works | Error Handling | T-02 | test_loader_fallback | |
| All | Performance: <50% time | Performance Section | T-05 | test_partitioned_perf | |