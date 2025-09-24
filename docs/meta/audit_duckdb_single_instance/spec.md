# Feature Specification — Ensure Single DuckDB Instance Usage

## Problem Statement
The codebase may have multiple or inconsistent DuckDB connection instances across modules, potentially leading to data synchronization issues, redundant resource usage, and maintenance challenges. We need to audit and enforce a single, shared DuckDB instance used everywhere to ensure consistency and efficiency.

## Scope
- In Scope:
  - Audit existing code for DuckDB connection points (e.g., in src/core/data_handler.py, data_handler_sqlite.py, and related modules).
  - Define a single connection manager for DuckDB.
  - Update references to use the shared instance.
  - Add tests to verify single instance usage with real data.
- Out of Scope:
  - Integration with other databases (e.g., SQLite if not replaced).
  - Performance optimizations beyond single instance enforcement.
  - External API or broker integrations (e.g., Dhan API).

## User Personas
- Developer: Needs consistent DB access to avoid bugs from multiple connections and ensure data integrity in trading simulations/backtests.
- Trader/Analyst: Relies on reliable data handling for accurate signal generation and portfolio management without discrepancies.

## User Stories
- As a developer, I want a centralized DuckDB connection manager, so that all modules share one instance to prevent data inconsistencies.
- As a developer, I want code audited to remove duplicate connection creations, so that resource usage is optimized and maintenance is simplified.
- As a trader, I want all data operations (loading, cleaning, querying) to use the single DB instance, so that backtests and scans produce reliable results with real market data.

## Acceptance Criteria
- Given the codebase, when auditing DB-related files, then no more than one connection creation point exists, managed centrally.
- Given any module attempting DB access, when using the shared instance, then queries execute without connection errors or duplicates.
- Given real CSV data loaded into DuckDB, when running backtest or scan, then data flows consistently without multiple DB files or sessions.
- Given tests for connection usage, when executed in duckDbData env with real data, then they pass verifying single instance (e.g., connection count == 1).
- Given the updated code, when reviewing diffs, then all changes are minimal, reversible, and linked to this spec.

## Constraints
- Performance: Single instance must handle concurrent reads/writes efficiently; use connection pooling if needed, but prefer simple shared con for DuckDB's in-memory/lightweight nature.
- Compliance: Adhere to no-mock-data rules; all verifications use real CSV files from data/ directory. No hardcoded secrets; use env vars for DB paths.