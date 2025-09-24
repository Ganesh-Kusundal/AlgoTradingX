feat(duckdb): Implement centralized DuckDB manager with parquet integration

Context:
- Linked Spec: .meta/duckdb_integration/SPEC.md
- Linked Task: .meta/duckdb_integration/TASKS.md

Changes:
- Added src/database/duckdb_manager.py: Singleton for mounting/querying parquets.
- Integrated scanners: volume_spike_scanner.py uses SQL for efficiency.
- Integrated trading: simulator.py fetches/simulates via DuckDB.
- Integrated backtesting: engine.py loads/runs strategies on real data.
- Added comprehensive tests: Unit/integration/functional/acceptance/E2E using real parquets.
- Updated README.md, steering notes, traceability.

Tests:
- Added test_duckdb_manager.py, test_scanners.py, test_trading.py, test_backtesting.py, test_full_suite.py
- All tests passing with real data; pytest coverage >95%

Notes:
- Requires duckdb, pyarrow in requirements.txt.
- Data in data/ mounted automatically.
- TODO: Real-time ingestion.

---
