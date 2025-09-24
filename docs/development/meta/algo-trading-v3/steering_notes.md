# Steering Notes for Algo Trading System v3

## Coding Conventions
- snake_case for variables, PascalCase for classes (consistent with v1/v2).
- Use type hints for all functions (e.g., def calculate_signals(self, event: MarketEvent) -> List[SignalEvent]).

## Tech Choices
- DB: SQLite (trading.db for local/self-contained; Ch. 7.8 adaptation from MySQL; schema for securities_master/minute_prices/trades/metrics/events_log).
- Data Source: Exclusive /data minute CSVs (e.g., AXISBANK_minute.csv 966175 rows); no external APIs (yfinance/Quandl/IB live sim only).
- Environment: duckDbData conda env (activate before all runs; packages: pandas, numpy, scikit-learn, matplotlib, streamlit, click, statsmodels, ibpy).
- Execution: SimulatedExecutionHandler for backtest (Ch. 14.2.5); IBLiveExecutionHandler placeholder for live (Ch. 14.3 with ibpy).
- Modeling: scikit-learn for regression/classification (Ch. 9), statsmodels for ADF/Hurst/CADF (Ch. 10), ensemble (Ch. 11.3 logistic/SVM/RF/PCA).
- Optimization: scikit-learn GridSearchCV for grid search (Ch. 16.2.2), custom walk-forward for CV (Ch. 16.2.1).
- Visualization: Matplotlib/Plotly for plots (Ch. 15.4 equity curves, Ch. 16.3.3 param heatmaps).

## Do / Don’t
- Prefer composition over inheritance for strategy modules (e.g., Strategy ABC with subclasses Ch. 15).
- Do not hardcode secrets (use .env for API keys if extending to live Ch. 14.3).
- Use real data only: All tests/validations on /data CSVs/SQLite (no mocks/stubs per rules/spec.mdc).
- Avoid overfitting: Enforce CV/grid search limits in optimization (Ch. 16.1.3); log warnings if Sharpe >2 without OOS validation.
- Follow rules/spec.mdc strictly: Test-first (pytest 100% coverage on real /data), human Diff Review approval, meta updates after each phase.

## Glossary
- Signal = buy/sell trigger event (Ch. 14.2.1 SignalEvent).
- Zone = supply-demand region for mean reversion (Ch. 15.3 pairs trading).
- Hedge Ratio = beta from OLS for pairs (Ch. 10.3.1 CADF).
- VaR = Value-at-Risk (Ch. 13.3.1 for risk assessment).

## Open Decisions
- [ ] Live IB Integration: Extend IBLiveHandler for full Ch. 14.3 (ibpy connect with keys in .env); decide on paper/live mode toggle.
- [ ] Scale to Multi-Symbol: Current single-symbol focus (AXISBANK); expand to all /data 50 symbols for portfolio (Ch. 12.2).
- [ ] HFT Latency Tuning: Current 0.1ms sim (Ch. 4.2.3); test with real VPS for <1ms if hardware available.
