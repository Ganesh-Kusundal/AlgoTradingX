# Steering Notes

## Coding Conventions
- Use snake_case for functions/vars (e.g., load_partitioned_bars); PascalCase for classes (e.g., PartitionedDataHandler).
- Docstrings for all new functions: Describe inputs/outputs, reference Ch. 7.8 for data handling.
- Type hints: Full (e.g., def get_bars_partitioned(symbol: str, ...) -> pd.DataFrame).

## Tech Choices
- Partitioning: PyArrow dataset for Hive compatibility (partition_cols=['symbol', 'date']); DuckDB ATTACH for mounting.
- DB: Stick to DuckDB 1.1.0; no SQLite changes beyond views.
- Validation: Pandas for repartition grouping; DuckDB for count/schema checks.

## Do / Don’t
- Do: Validate row counts pre/post repartition with real data (no assumptions).
- Do: Use CLI flags for opt-in (e.g., --use-partitioned) during transition.
- Don’t: Alter original `data/` files; keep flat for fallback.
- Don’t: Partition full history if >1 year; start with recent dates for testing.
- Prefer: Query pruning over full scans; test EXPLAIN on real queries.

## Glossary
- Hive Partition: Directory-based metadata (e.g., symbol=AXISBANK/date=2023-01-01) for columnar pruning.
- Pruning: DuckDB skips irrelevant partitions in WHERE clauses.

## Open Decisions
- [ ] Full vs. sampled repartition: Repartition all symbols or top 50? (Decide based on disk space post-Task 1).
- [ ] Compression: Use snappy (default) or zstd for larger files?
- [ ] Date range: Partition all historical data or last 1-2 years? (Validate with benchmark in Task 5).