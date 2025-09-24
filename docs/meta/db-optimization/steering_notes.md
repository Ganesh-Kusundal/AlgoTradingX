# Steering Notes

## Coding Conventions
- snake_case for vars, PascalCase for classes.

## Tech Choices
- DB: DuckDB
- Broker: Dhan API v2
- Connection Pool: Custom Python queue-based pool for duckdb.connect()
- Benchmarking: time.perf_counter() and statistics module for timings
- Testing: pytest with real data, no mocks

## Do / Don’t
- Prefer composition over inheritance for data handlers
- Do not hardcode secrets (e.g., DB paths from config)
- Always use pooled connections for production-like loads
- Do not use synthetic data; load from real CSV/parquet in data/

## Glossary
- Signal = buy/sell trigger
- Zone = supply-demand region
- CPR = Central Pivot Range: pivot=(H+L+C)/3, BC=(H+L)/2, TC=(pivot+BC)/2
- Pool = Connection pool for efficient DB access

## Open Decisions
- [ ] Exact pool size default (e.g., 10 or CPU-bound?)
- [ ] Integration with async if future event loop in core/event.py