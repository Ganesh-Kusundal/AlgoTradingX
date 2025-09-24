# Steering Notes — DuckDB Integration

## Coding Conventions
- Use snake_case for functions/variables, PascalCase for classes.
- All data access via duckdb_manager.query_data(sql).
- SQL queries should be parameterized where possible.

## Tech Choices
- Database: DuckDB with parquet read support.
- Data: Real minute parquets in data/; no mocks.
- Testing: pytest with real data; no mocking.

## Do / Don’t
- Do: Use views for symbols in mount_data.
- Don’t: Hardcode paths beyond base_data; use manager.
- Prefer SQL for complex joins over pandas.

## Glossary
- Signal: Buy/sell trigger from scanners.
- Backtest: Historical strategy simulation.

## Open Decisions
- [ ] Add real-time data ingestion.
- [ ] Optimize for multi-day queries.

## Compatibility & Performance Notes
- ohlcv View: Optional consolidated view (UNION symbol views) for legacy SQL. Enable with create_ohlcv=True in mount_data for tests; subset for speed (<1s creation).
- Test Markers: Use -m real_data for new DuckDB tests (fast, real data). -m legacy for old (skip for CI to avoid I/O).
- Subset Data: For dev/tests, mount subset_symbols to avoid full data scan (50+ GB).
