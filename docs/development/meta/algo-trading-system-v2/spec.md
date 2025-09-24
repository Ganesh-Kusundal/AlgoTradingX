# Feature Specification — Algo Trading System v2: SQLite Database Integration with /data Directory

## Problem Statement
Develop a revised version (v2) of the Algo Trading System by modifying the v1 plan to integrate the provided real minute-level CSV data files in the `/data` directory (e.g., AXISBANK_minute.csv, HDFCBANK_minute.csv, covering 50+ Indian equities) as the exclusive primary data source for all system operations, including data ingestion, statistical modeling, strategy development and execution, risk assessment, performance measurement, optimization, and comprehensive validation, while using SQLite as the lightweight, serverless database backend for the securities master and storage needs to ensure a self-contained setup, ensuring the entire workflow uses this dataset and SQLite to simulate and test high-frequency trading strategies while fully adhering to the book's concepts (Ch. 3-16) from "Successful Algorithmic Trading" and the strict rules for real-data driven development with complete meta-file documentation.

## Scope
- In Scope:
  - Data Platform: Use `/data` minute CSVs as the sole data source; implement SQLite database (lightweight adaptation of Ch. 7.8 MySQL) for securities master to ingest and query these files; advanced processing for minute data (Ch. 8: cleaning, frequency handling, continuous futures if applicable) using only /data files.
  - Modeling: All Ch. 9 statistical learning (regression, classification, supervised/unsupervised) trained on /data minute series; time series (Ch. 10: ADF/Hurst/cointegration) for intraday mean reversion on pairs from /data (e.g., HDFCBANK vs. ICICIBANK).
  - Forecasting: Ch. 11 models (logistic/SVM/RF/PCA) on /data for index-like prediction (e.g., NIFTY sim using BANKNIFTY_minute.csv as S&P proxy); ensemble for minute-level signals.
  - Performance/Risk: Ch. 12 full metrics (trade analysis on minute trades, drawdowns for intraday); Ch. 13 full (Kelly on minute returns, VaR for high-freq risk) using /data.
  - Engine: Event-driven (Ch. 14) with simulated live on /data minute streams; HFT sim (Ch. 4.2.3) for 1-min bars from SQLite.
  - Strategies: All Ch. 15 adapted to minute data (MA crossover on AXISBANK_minute.csv, pairs on HDFCBANK/ICICIBANK, forecasting on TATAMOTORS); plotting (15.4) for intraday equity curves.
  - Optimization: Ch. 16 param opt/CV/grid search on /data minute grids (e.g., optimize z-scores for pairs on 1-year WIPRO_minute.csv).
  - Production: CLI/Streamlit with /data loading; real validation using these files (no external fetches).
  - SQLite Backend: Local SQLite file (trading.db) for all storage/querying (Ch. 7.8 adaptation: schema for minute data, sqlite3/SQLAlchemy); ingest /data CSVs to SQLite for all operations; no server required.
- Out of Scope:
  - MySQL/Server DB: Use SQLite instead (no MySQL installation); SQLite file for all needs, avoiding server dependencies.
  - External Data: No yfinance/Quandl or live APIs; static /data only (assume ~50 symbols, 1+ year minute data sufficient for book validations).
  - Non-Minute Data: Process raw minute data; no up/down sampling (Ch. 8.2.3 intraday focus).
  - Live Execution: Simulated only; book live (Ch. 14.3) out-of-scope for data constraint and SQLite local focus.
  - Hardware HFT: Software colocation sim (Ch. 4.2.3); no real VPS or hardware requirements.

## User Personas
- <SQLite-Enabled Quant Trader>: A trader focusing on high-frequency strategies using the provided /data minute files; requires SQLite (lightweight Ch. 7.8 alt to MySQL) for local data storage and querying, fast backtesting on AXISBANK_minute.csv to test MA/pairs (Ch. 15) without any server setup or external dependencies.
- <Data-Centric Book Implementation Researcher>: A researcher or developer implementing and validating all book models (Ch. 9-11) using /data; needs tools for time series analysis (Ch. 10 ADF/Hurst/cointegration) and optimization (Ch. 16) tailored to the HDFCBANK_minute.csv dataset, with SQLite providing quick, self-contained queries.
- <Local System Compliance Auditor>: An auditor ensuring bias-free backtesting (Ch. 3), full risk assessment (Ch. 13), and performance measurement (Ch. 12) using only /data; requires validation