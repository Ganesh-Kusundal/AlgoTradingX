# Technical Design — Algo Trading System v3: Rules-Driven Master Planner

## Architecture Context
v3 evolves the system into a rules-enforced, production-grade platform from v2, fully realizing the book's concepts (Ch. 3-16) with /data minute CSVs as the exclusive source and SQLite as the DB. The event-driven core (Ch. 14) is extended for HFT sim (Ch. 4.2.3), all modeling (Ch. 9-11) on /data, risk/performance (Ch. 12-13), strategies (Ch. 15), and optimization (Ch. 16). DDD layers: Domain (book entities with rules compliance), Application (CLI/Backtest with /data/SQLite loaders enforcing spec.mdc workflow), Infrastructure (/data CSV handlers + SQLite for storage/query), Presentation (Streamlit/CLI with real-time metrics). The master planner (master_prompt.md) enforces rules/spec.mdc: step-by-step execution, test-first (pytest 100% coverage on real /data), human Diff Review approval, meta updates, no mocks/external calls, duckDbData env.

- **Domain Layer**: Entities (Events, Strategies, Portfolio) extended for rules (e.g., Strategy ABC enforces test-first signal generation Ch. 15); RiskManager for Ch. 13 (VaR/Kelly with real /data returns).
- **Application Layer**: Backtest orchestrates phases via master prompt; CLI commands (data_loader.py, backtest.py) integrate phases I-IX; optimization module for Ch. 16 grid/CV on /data.
- **Infrastructure Layer**: SQLiteDataHandler loads /data to trading.db (Ch. 7.8 schema: securities_master/minute_prices/trades/metrics/events_log); data_cleaner.py for Ch. 8.5 (outliers/NaNs/gaps on minute data).
- **Presentation Layer**: Streamlit dashboard (dashboard.py) for Ch. 12-13 metrics/plots (equity curves Ch. 15.4, VaR heatmaps); CLI enforces rules (e.g., --validate-data, --run-phase).

## Data Flow
1. **Input**: /data minute CSVs (e.g., AXISBANK_minute.csv 966175 rows) loaded via data_loader.py to SQLite (trading.db); real validation (Ch. 8.5 no NaNs/outliers/gaps); duckDbData env activation.
2. **Processing**: Event loop (Ch. 14) streams minute bars from SQLite (MarketEvent); Strategy generates signals (Ch. 15 MA/pairs/forecasting on /data); Portfolio updates positions/equity (Ch. 12 returns/drawdowns); Execution sim fills (Ch. 14.2.5 slippage); Risk computes VaR/Kelly (Ch. 13) on real returns.
3. **Output**: Metrics/plots to dashboard (Ch. 12-13); optimized params from grid search (Ch. 16); logs to SQLite events_log; all meta files updated per rules (traceability to SPEC/DESIGN/TASKS).

## Interfaces
- **Function Signatures**: DataHandler.get_latest_bars(symbol, N) → List[Bar] from SQLite (/data minute); Strategy.calculate_signals(event) → SignalEvent (rules-test first); Portfolio.update_fill(fill) → equity curve with VaR/Kelly (Ch. 13.3.1/13.2.1); ExecutionHandler.execute_order(order) → FillEvent (sim with Ch. 3.4 costs).
- **API Endpoints**: No external APIs; internal (e.g., /api/backtest-run POST {params: dict} → JSON metrics for Phase VIII).
- **CLI Commands**: `algo-trading backtest --strategy ma --params '{"short":50,"long":200}' --data-dir /data --sqlite trading.db` (Phase VIII); `algo-trading optimize --grid '{"short":[40,50,60],"long":[180,200,220]}' --phase IX` (Ch. 16); `algo-trading validate --test-coverage 100` (rules enforcement).

## Database Schema
- **SQLite (trading.db Ch. 7.8 adapted)**: securities_master (id, symbol UNIQUE from /data filenames, sector, currency='INR'); minute_prices (id, security_id FK, timestamp, open/high/low/close/adj_close/volume UNIQUE on security_id/timestamp, INDEX idx_security_timestamp); trades (id, timestamp, security_id FK, side, quantity, price, pnl, strategy, var_95, kelly_f, book_ch, INDEX idx_strategy_timestamp); metrics (id, run_id UNIQUE, run_date, strategy, sharpe, cagr, max_dd, total_return, hit_rate, var_95, book_validation, INDEX idx_strategy_run); events_log (id, timestamp, type, symbol, data JSON, strategy, book_ch, INDEX idx_type_timestamp).

## Error Handling
- **Data/Validation (Ch. 8.5)**: CLI flags --validate for NaNs/outliers/gaps; halt if /data missing (rules: request clarification); log to events_log (JSON for traceability).
- **Model/Strategy**: Test-first (pytest raises on invalid /data); human Diff Review rejects non-compliant code; fallback to sim execution if live fails (no mocks, real error handling).
- **Execution**: Simulated fills with slippage (Ch. 3.4.2); log rejections to events_log; retry logic for partial fills.
- **General**: Rules halt on real data unavailability; all errors in Diff Review for approval; no external calls (yfinance/IB sim only).

## Observability
- **Logs**: Python logging to file/console; SQLite events_log for all events (MarketEvent with /data timestamp, SignalEvent with strategy/book_ch).
- **Metrics**: Streamlit dashboard (dashboard.py) for Ch. 12-13 metrics/plots (equity curves Ch. 15.4, VaR heatmaps); Phase VII dashboard shows Phase progress (e.g., CV scores Ch. 16.2.1).
- **Monitoring**: Pytest coverage reports (100% required per rules); CLI --status shows phase completion, test pass/fail, meta updates.

## Performance
- **Complexity**: Event loop O(n events); SQLite O(log n) queries (indexed on timestamp/security_id); optimization O(grid_size * backtest_time) <5min for 5M /data rows (multiprocessing Ch. 16.1.2); vectorized pandas for cleaning (Ch. 8.5).
- **Caching**: SQLite indexes for fast minute bar retrieval; cache recent bars in DataHandler (LRU for HFT sim Ch. 4.2.3).
- **Scalability**: duckDbData env (activate before runs); parallel opt with joblib (n_jobs=-1 for Ch. 16 grid); target <10min full system run on standard desktop.
