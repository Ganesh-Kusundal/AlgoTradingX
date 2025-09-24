# AlgoTrading Copilot Instructions

## Project Overview
This is an event-driven algorithmic trading system for Indian equities using minute-level parquet data in `data/`. It simulates high-frequency intraday trading without live APIs, focusing on backtesting, strategy optimization, and risk management. Follows principles from "Algorithmic Trading" by Ernie Chan (Ch. 3-16). Development is phased (see `meta/algo-trading-v3/`), rules-driven (no mocks, real data only, test-first with 100% coverage).

Key components:
- **Core**: Event queue in `src/core/` processes MarketEvent → SignalEvent → OrderEvent → FillEvent.
- **Data**: Parquets loaded to DuckDB/SQLite via `src/database/` (e.g., `data_loader.py` mounts `data/`).
- **Strategies**: In `src/strategies/` (e.g., MA crossover Ch. 15.1, pairs trading Ch. 15.3).
- **Backtesting**: `src/backtesting/engine.py` simulates trades with slippage (Ch. 3.4.2).
- **UI**: Streamlit dashboard in `src/dashboard.py` for metrics (Sharpe >1, drawdown <-5%).

Data flow: Load parquet (e.g., `AXISBANK_minute.parquet`) → Validate (Ch. 8.5: forward-fill NaNs, log outliers) → Event loop → Strategy signals → Portfolio updates (Kelly/VaR Ch. 13) → Simulated fills.

## Developer Workflows
- **Setup**: `source .venv/bin/activate; pip install -r requirements.txt` (duckdb, pandas, pytest). Use `duckDbData` env for runs.
- **Build/Run**: No build step. Run backtests via CLI: `python -m src.backtesting.engine --symbols AXISBANK --strategy ma --params '{"short":50,"long":200}'`. Benchmark: `make bench`.
- **Test**: `pytest tests/ -m real_data -v --cov=src --cov-report=html` (markers: real_data for parquets). Full validation: `make validate_db`. Ensure no lookahead bias (Ch. 3.2.2).
- **Debug**: Use `scripts/run_scanners.py` for signal testing. Logs to SQLite `events_log` table. Dashboard for equity curves.
- **Optimization**: Grid search in `src/backtesting/` (Ch. 16); parallel with joblib (n_jobs=-1).

## Conventions and Patterns
- **Architecture**: DDD layers (Domain: entities in `src/core/`; Application: `src/backtesting/`; Infrastructure: `src/database/` for DuckDB/SQLite; Presentation: `src/dashboard.py`). SOLID: ABCs for extensibility (e.g., `Strategy` in `src/core/strategy.py`).
- **Data Handling**: Always use real parquets from `data/`; prefer partitioned in `data/partitioned/` for faster queries (mount via DuckDB with PARTITION_BY symbol,date). Schema: timestamp, open/high/low/close/volume, symbol, date. No external fetches (yfinance/IB simulated only). Fallback to flat if partitioned missing.
- **Strategies**: Implement as subclasses of `Strategy` ABC. Generate `SignalEvent` on `MarketEvent`; example MA in `src/strategies/moving_average.py`: `if short_ma > long_ma: yield SignalEvent('BUY', symbol)`.
- **Risk/Performance**: Apply Kelly criterion (Ch. 13.2.1) in `src/core/portfolio.py`; compute Sharpe/hit rate/drawdown in backtest results (target Sharpe >1 Ch. 12.2.2).
- **Testing**: Test-first; unit/integration in `tests/` (e.g., `test_strategy.py` asserts signals on sample bars). Use real data subsets; coverage 100%.
- **Commits**: Update `meta/` DESIGN/TASKS files post-changes. Human diff review for rules compliance (e.g., no mocks).

## Integrations and Dependencies
- **DB**: DuckDB for querying parquets (`src/database/db_manager.py`); fallback SQLite (`trading.db` schema in `meta/`).
- **External**: No live integrations; simulated execution in `src/core/execution.py`. Libs: pandas for vectorized ops, plotly for plots.
- **Cross-Component**: Events via queue (thread-safe); signals trigger portfolio orders. Validate integrations with `tests/integration/test_end_to_end.py`.

Reference: `meta/algo-trading-v3/design.md` for phases; `rules/new_plan/spec.mdc` for rules; `README.md` for usage examples.