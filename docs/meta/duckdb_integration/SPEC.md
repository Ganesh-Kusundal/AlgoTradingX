# Feature Specification — Centralized DuckDB with Parquet Integration

## Problem Statement
The project currently may rely on multiple data access methods or in-memory processing, leading to inefficiencies in handling large parquet datasets for algorithmic trading tasks like scanning, trading, and backtesting. A centralized DuckDB instance using parquet files will provide efficient, unified data access across the project.

## Scope
- In Scope:
  - Create a singleton DuckDB manager for mounting and querying parquet files in data/.
  - Integrate manager with scanners (src/scanners/), trading (src/trading/), and backtesting (src/backtesting/).
  - Add unit, integration, and functional tests using real parquet data (e.g., ADANIPORTS_minute.parquet, AXISBANK_minute.parquet).
  - Ensure no mock data; all tests use actual files.
- Out of Scope:
  - Real-time data ingestion or external API integrations.
  - Full production deployment.

## User Personas
- Algorithmic Trader: Needs efficient data queries for signal generation, trade execution, and strategy validation without loading entire datasets into memory.

## User Stories
- As an Algorithmic Trader, I want a centralized DuckDB manager, so that I can query parquet data efficiently across modules without redundant loads.
- As a Developer, I want integrated modules using the manager, so that scanners, trading, and backtesting share a consistent data layer.
- As a Tester, I want comprehensive tests on real data, so that integrations are validated end-to-end.

## Acceptance Criteria
- Given a DuckDB manager, When initialized, Then it mounts data/ directory and allows SQL queries on parquet files.
- Given scanners updated to use manager, When running a scan (e.g., volume spikes), Then results match pandas-based baseline on real data.
- Given trading module updated, When simulating trades, Then data fetches use DuckDB queries without errors.
- Given backtesting updated, When running a backtest on historical data, Then it loads via manager and produces reproducible results.
- Given tests, When executed with pytest, Then all unit/integration/functional tests pass using real parquet files, with 100% coverage for manager.

## Constraints
- Performance: Queries must handle minute-level data for multiple symbols without exceeding 5s latency for typical scans.
- Compliance: Use only local real data; no external calls.
- Tech: DuckDB with parquet; Python 3.x; no mocks in tests.
