# Technical Design — Hive Partitioning for Data Optimization

## Architecture Context
This feature enhances the Infrastructure layer (`src/database/`) to support Hive-partitioned parquets, fitting into the DDD structure: Domain (unchanged entities like MarketEvent), Application (backtesting/strategies now query partitioned data via updated loaders), Infrastructure (partition-aware DataHandler and DuckDB mounting), Presentation (CLI flags for partitioning, dashboard metrics on load times). It aligns with Ch. 7.8 (data storage) and Ch. 8.5 (validation) by enabling efficient querying without altering core event flow. Backward compatibility ensures seamless adoption; no impact on simulated execution or risk modules.

## Data Flow
1. **Input**:
   - Existing flat parquets in `data/` (e.g., `AXISBANK_minute.parquet` with schema: timestamp (datetime), symbol (str), open/high/low/close/volume (float/int)).
   - Repartition script scans files, groups by symbol (extract from filename) and date (from timestamp column, YYYY-MM-DD), writes to `data/partitioned/symbol=<symbol>/date=<date>/*.parquet` using pyarrow.
   - Real validation: Row counts match pre/post (DuckDB query `SELECT COUNT(*) FROM 'data/AXISBANK_minute.parquet'` vs. `SELECT COUNT(*) FROM 'data/partitioned' WHERE symbol='AXISBANK'`).

2. **Processing**:
   - Updated `data_loader.py`: Detect partitioned dir; if exists, mount to DuckDB as `ATTACH 'data/partitioned' AS partitioned_db (FORMAT PARQUET, PARTITION_BY (symbol, date))`; else fallback to flat.
   - `db_manager.py`: Add method `load_partitioned_data(symbols, start_date, end_date)` using `SELECT * FROM partitioned_db WHERE symbol IN (...) AND date BETWEEN ...` for pruning.
   - Backtesting (`engine.py`): Replace flat loads with `db_manager.get_bars_partitioned(symbol, start, end)` → yields MarketEvents.
   - Strategies/Scripts: Update imports to use partitioned loader (e.g., `run_scanners.py` queries specific partitions for volume spikes).
   - Validation: Post-load, run Ch. 8.5 checks (forward-fill NaNs, log outliers) on partitioned views.

3. **Output**:
   - Partitioned structure in `data/partitioned/`; DuckDB virtual tables for queries.
   - Updated CLI: `python scripts/repartition_data.py --symbols AXISBANK --output data/partitioned` for one-time conversion.
   - Metrics: Log load times to `events_log`; dashboard tab for partition stats (e.g., rows per partition via `DESCRIBE partitioned_db`).
   - Tests: New test suite in `tests/database/test_partitioned_loader.py` asserts pruning (e.g., query on non-matching date returns 0 rows fast).

## Interfaces
- **Function Signatures**:
  - `repartition_data.py`: `def repartition_parquet(input_path: str, output_dir: str, symbols: List[str]) -> None` (uses pd.read_parquet, groupby date, pyarrow.write_to_dataset).
  - `data_loader.py`: `def mount_partitioned_db(conn: duckdb.DuckDBPyConnection, path: str) -> None` (ATTACH with partition spec).
  - `db_manager.py`: `def get_bars_partitioned(self, symbol: str, start_date: str, end_date: str) -> pd.DataFrame` (pruned SELECT).
  - `engine.py`: `self.data_handler = PartitionedDataHandler(symbols, start, end)` (subclass of DataHandler ABC).
- **CLI Commands**:
  - `python scripts/repartition_data.py --help` (flags: --symbols, --dry-run for validation).
  - Existing backtest CLI auto-detects: `python -m src.backtesting.engine --use-partitioned` (default True post-update).
- **No API Endpoints**: Internal only; future Streamlit button for repartitioning.

## Database Schema
- **DuckDB Virtual Tables**:
  - `partitioned_db`: Auto-inferred from parquets (columns: timestamp, symbol, open, high, low, close, volume); partitions: symbol (str), date (date).
  - Add to `trading.db` (SQLite fallback): Mirror view `CREATE VIEW partitioned_view AS SELECT * FROM partitioned_db` for compatibility.
  - Indexes: DuckDB auto-handles partitions; add `CREATE INDEX idx_timestamp ON partitioned_db(timestamp)` if needed for non-partitioned queries.

## Error Handling
- **Repartitioning**: If input file corrupt (pyarrow error), log and skip symbol; validate output row counts match input.
- **Loading**: If `data/partitioned/` missing, fallback to flat `data_loader.mount_flat()`; raise ValueError if both fail (e.g., no data).
- **Queries**: DuckDB partition mismatch (e.g., invalid date) returns empty DF gracefully; log warnings for partial data.
- **General**: All errors logged to `events_log` (e.g., "Partition load failed for AXISBANK, using flat"); no crashes, request clarification if data unavailable.

## Observability
- **Logs**: Python logging (INFO: "Mounted partitioned_db with X partitions"); DuckDB query logs for EXPLAIN PLAN on first load.
- **Metrics**: In `dashboard.py`, add gauge for load time (before/after partitioning); table of partition counts (e.g., `SELECT symbol, date, COUNT(*) FROM partitioned_db GROUP BY 1,2`).
- **Monitoring**: Pytest markers `partitioned_data` for tests; coverage on new loaders; benchmark script extension for query perf (e.g., time SELECT on 1M rows).

## Performance
- **Complexity**: Repartition O(n rows) per file (~1-2min for 1M rows AXISBANK with pyarrow); queries O(p pruned partitions + scan) vs. O(full scan), target 50-80% speedup for date/symbol filters (Ch. 7.8 efficiency).
- **Caching**: DuckDB in-memory caching for repeated queries; LRU in DataHandler for recent bars (Ch. 4.2.3).
- **Scalability**: Handles all ~500 symbols in `data/`; parallel repartition with joblib (n_jobs=-1); <10min full conversion on standard machine; queries scale with partitions (no full scans).