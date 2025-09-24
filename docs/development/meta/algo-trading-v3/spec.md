# Feature Specification — Algo Trading System v3: Rules-Driven Master Planner

## Problem Statement
Develop version 3 (v3) of the Algo Trading System as a production-ready, rules-driven platform that fully implements the concepts from "Successful Algorithmic Trading" (Ch. 3-16), using the provided /data minute CSV files as the exclusive data source and SQLite as the lightweight database, following the strict rules from rules/spec.mdc for a spec-driven, step-by-step workflow with real-data validation, test-first development, and complete meta-file documentation to ensure a scalable, self-contained high-frequency trading system for Indian equities, serving as a master planner/checklist for automated enforcement in dev assistants/IDEs.

## Scope
- In Scope:
  - Rules-Driven Workflow: Follow rules/spec.mdc for all phases (SPEC → DESIGN → TASKS → Execution → Diff → Commit), using duckDbData conda env, no mocks/stubs, real /data only, and full testing/integration for the entire system.
  - Data Platform: Load /data CSVs (e.g., AXISBANK_minute.csv) to SQLite (trading.db); advanced cleaning (Ch. 8.5 outliers/NaNs/gaps), support for minute/tick data from /data.
  - Modeling: All Ch. 9 statistical learning (regression/classification/supervised/unsupervised) on /data; Ch. 10 time series (ADF/Hurst/cointegration for mean reversion); Ch. 11 forecasting (logistic/SVM/RF/PCA ensembles for index prediction).
  - Performance/Risk: Ch. 12 full metrics (trade analysis, returns/risk/drawdowns); Ch. 13 all risks (strategy/portfolio/counterparty/operational), Kelly Criterion, VaR.
  - Engine: Event-driven (Ch. 14) with simulated/live execution; HFT sim (Ch. 4.2.3).
  - Strategies: All Ch. 15 (MA crossover, S&P forecasting, pairs trading) adapted to /data minute data; plotting (15.4).
  - Optimization: Ch. 16 param opt (walk-forward CV, grid search) on /data, avoiding overfitting (16.1.3).
  - Production: CLI/Streamlit dashboard with /data/SQLite; real validation, no external APIs.
  - Environment: duckDbData conda env