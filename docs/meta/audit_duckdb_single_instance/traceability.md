# Traceability Matrix

| User Story | Acceptance Criteria | Design Element | Task ID | Test Case | Commit |
|------------|----------------------|----------------|---------|-----------|--------|
| US-01: Centralized DuckDB manager | AC-01: Single creation point | Architecture Context, Interfaces | T-02 | test_single_connection_instance (verify id(conn) same) |  |
| US-01 | AC-02: Queries via shared instance no errors | Data Flow, Error Handling | T-02, T-03 | test_execute_query_real_data (load/query CSV) |  |
| US-02: Audit remove duplicates | AC-03: No direct connects remain | Audit Summary (Steering) | T-01, T-04 | test_no_duplicate_connects (static analysis or runtime count) |  |
| US-02 | AC-04: Tests verify single instance with real data | Observability, Performance | T-04, T-05 | test_end_to_end_backtest_single_db |  |
| US-03: Consistent data ops | AC-05: Changes minimal, linked to spec | All sections | T-03, T-04 | test_integration_data_flow (load/clean/scan real CSV) |  |
| US-03 | AC-05 | All sections | T-04 | test_breakout_scanner_single_instance, test_cpr_scanner_single_instance (scanners with shared conn) |  |