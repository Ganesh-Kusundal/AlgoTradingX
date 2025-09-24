# Steering Notes for Algo Trading System v2

## Coding Conventions
- snake_case for vars, PascalCase for classes (consistent with v1 and book style).
- Use type hints for all functions (e.g., def calculate_signals(self, event: MarketEvent) -> List[SignalEvent]:).

## Tech Choices
- DB: DuckDB (lightweight alternative to MySQL from Ch. 7.8; supports SQL for analytics on historical data; easy local setup).
- Broker: Dhan API v2 for live execution simulation (book's IB focus in Ch. 14.3; ibpy for full IB if needed, but Dhan for accessibility).
- Data Sources: yfinance for real historical/live (Ch. 8.3.1 free sources); Quandl fallback; MySQL for production storage (Ch. 7.8).
- Modeling: Scikit-learn for all Ch. 9-11 (regression/classification/time series); statsmodels for OLS/ADF (Ch. 10).
- Optimization: Scikit-learn GridSearchCV with k-fold (Ch. 16.2); multiprocessing for grids.
- Execution: ibpy for IB live (Ch. 14.3); simulated for backtest.
- UI: Streamlit for dashboard (modern, interactive for Ch. 12/15 plotting); Click for CLI.
- Testing: Pytest with real data (yfinance fetches); >90% coverage targeting book validations.

## Do / Don’t
- Prefer composition: Extend strategies via composition (e.g., add ADF to MeanReversionStrategy).
- Do not hardcode secrets: Use .env for API keys (Dhan/IB); load via python-dotenv.
- Use real data only: yfinance/Quandl for all fetches; validate in tests (no mocks per rules).
- Avoid lookahead bias: Event-driven queue ensures sequential processing (Ch. 3.2.2).

## Glossary
- Signal = buy/sell trigger event (Ch. 15).
- Zone = supply-demand region for mean-reversion (Ch. 15.3).
- Hedge Ratio = beta from OLS for pairs (Ch. 10.3.1).
- VaR = Value-at-Risk (Ch. 13.3.1).

## Open Decisions
- [ ] Live HFT colocation: Simulate via low-latency asyncio (Ch. 4.2.3); real VPS needed?
- [ ] MySQL vs. DuckDB: DuckDB for local; migrate to MySQL for prod scale (Ch. 7.8.3 schema ready).
