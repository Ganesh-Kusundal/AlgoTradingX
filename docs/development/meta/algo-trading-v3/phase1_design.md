# Technical Design — Phase I: Trading Systems Foundation for v3

## Architecture Context
Phase I establishes the foundational framework for v3, defining strategy objectives, asset classes, execution constraints, research goals, and success metrics using /data minute CSVs as the exclusive source and SQLite as the DB, aligning with Ch. 3-5 foundation concepts and rules/spec.mdc for real-data validation in duckDbData env. The design fits into the overall v3 DDD: Domain (framework entities for strategy/risk), Application (CLI/Backtest foundation), Infrastructure (/data/SQLite base), Presentation (initial metrics display). This phase sets up the structure for subsequent phases (e.g., Phase II backtesting biases Ch. 3), ensuring no mocks, test-first, and traceability to SPEC.

- **Domain Layer**: Define StrategyFramework entity (object for objectives/assets/constraints); MetricsValidator for Ch. 12.2.2 Sharpe/hit rate targets; RiskPlaceholder for Ch. 13 stubs (VaR/Kelly on /data returns).
- **Application Layer**: CLI command for foundation setup (e.g., `algo-trading foundation --define-framework`); initial Backtest stub with /data symbol mapping.
- **Infrastructure Layer**: SQLiteDataHandler extension for /data symbols (add AXISBANK to securities_master); data_loader.py for loading /data to SQLite.
- **Presentation Layer**: Basic Streamlit page for foundation metrics (e.g., /data stats display Ch. 12.1.1).

## Data Flow
1. **Input**: /data minute CSVs (e.g., AXISBANK_minute.csv 966175 rows) as exclusive source; duckDbData env activation; no external fetches.
2. **Processing**: Load /data via data_loader.py to SQLite (trading.db Ch. 7.8 schema); define framework in strategy.py (objectives: intraday /data equities, assets: /data symbols like HDFCBANK, constraints: sim shorting Ch. 13.1.4); set research goals in config.py (Sharpe >1 Ch. 12.2.2, hit >55% Ch. 11.1.1, DD < -5% Ch. 12.2.3).
3. **Output**: Updated securities_master with /data symbols; foundation metrics logged to SQLite metrics table (Ch. 12); initial dashboard tab for framework overview.

## Interfaces
- **Function Signatures**: StrategyFramework.define(objectives, assets, constraints) → Dict (foundation config); MetricsValidator.compute_targets(returns) → Dict (Sharpe/hit/DD); DataLoader.load_to_sqlite(/data_dir) → int rows_loaded (Ch. 8.5 validation).
- **CLI Commands**: `algo-trading foundation init --data-dir data --symbols AXISBANK HDFCBANK` (loads /data to SQLite, defines framework); `algo-trading foundation validate --metrics sharpe,hit,dd` (checks targets on loaded data).
- **API Endpoints**: Internal (e.g., /api/foundation-status GET → JSON {objectives, assets, metrics_targets} for dashboard).

## Database Schema
- **SQLite Extensions for Phase I**: Add foundation_config table (id INTEGER PRIMARY KEY, objectives TEXT, assets JSON, constraints JSON, research_goals JSON, success_metrics JSON, created_date DATETIME); index on created_date for queries.

## Error Handling
- **Data/Validation**: data_loader.py --validate flags NaNs/outliers/gaps (Ch. 8.5); halt if /data missing (rules: request clarification); log foundation errors to SQLite events_log.
- **Framework/Model**: Test-first (pytest raises on invalid /data for targets); human Diff Review rejects non-compliant foundation config.
- **General**: Rules halt on real data unavailability; all errors in Diff Review for approval; no external calls.

## Observability
- **Logs**: Log foundation setup to SQLite events_log (e.g., "Ch. 3 foundation defined: intraday /data equities"); console for CLI output.
- **Metrics**: Initial metrics in dashboard (e.g., /data stats: total rows loaded, symbols count).
- **Monitoring**: Pytest for phase (test_phase1_foundation.py: assert framework dict has objectives/assets, metrics targets >0).

## Performance
- **Complexity**: Phase I O(1) for definition; data load O(n /data rows) <1min for 1 symbol (966175 rows AXISBANK); vectorized pandas for any processing.
- **Caching**: SQLite index on securities_master for symbol mapping; cache framework config in memory.
- **Scalability**: duckDbData env; <2min total phase run on standard desktop.
