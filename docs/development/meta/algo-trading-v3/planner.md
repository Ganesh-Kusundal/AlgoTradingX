# Master Planner for Algo Trading System v3: Rules-Driven Execution Roadmap

This master planner enforces the rules/spec.mdc workflow for implementing the Algo Trading System v3. It integrates the provided plan of action (Phases I-IX) as a structured, executable checklist, ensuring step-by-step execution in duckDbData conda env with real /data minute CSVs, no mocks/stubs, test-first development, human Diff Review approval, and full meta-file updates. The planner is designed for dev assistants/IDEs to automate enforcement, halting on issues and requesting clarification.

## Enforcement Directives
- **Environment Activation**: Before any command, activate `conda activate duckDbData`. Install packages if needed: `conda install -c conda-forge pandas numpy scikit-learn matplotlib streamlit click statsmodels ibpy -y`. All work in this env only.
- **Data Source**: Exclusive use of /data minute CSVs (e.g., AXISBANK_minute.csv for Indian equities, ~50 symbols, 1+ year data). Load via `python3 src/data_loader.py --dir data --symbols AXISBANK --validate` to SQLite (trading.db). No external APIs (yfinance/Quandl/IB live unless confirmed). Halt if /data missing; request clarification.
- **No Mocks/Stubs**: All tests exercise real /data/SQLite (e.g., actual pandas.read_csv, sqlite3.connect queries). No fakes/simulations except simulated execution for backtest (Ch. 14.2.5).
- **Test-First Workflow**: For each task/phase, write failing pytest tests first (unit/integration/functional/acceptance using real /data), then minimal code to pass. Run `pytest --cov=100 --cov-report=html` and attach results/logs/coverage to Diff Review.
- **Human Approval**: After each phase/task, prepare Diff Review (show changes, test results, logs), pause for approval. Update Traceability/Steering Notes on commit using template.
- **Meta Files**: Maintain .meta/algo-trading-v3/ files per templates (SPEC/DESIGN/TASKS/STEERING_NOTES/TRACEABILITY/DIFF_REVIEW/COMMIT_MESSAGE). Traceability links stories to phases/tasks.
- **Compliance Halt**: If real data unavailable or test fails (e.g., /data load error), halt and request clarification. No proceeding without real system calls (e.g., real SQLite queries on loaded /data).

## Phases (Sequential Execution)
Execute phases in order. For each, output updated meta files (SPEC/DESIGN/TASKS for that phase), execute with test-first, Diff Review, commit after approval.

**Phase I – Trading Systems Foundation**
1. Define Strategy Framework: Objectives: high-frequency intraday trading on /data Indian equities (Ch. 15 focus); asset classes: equities from /data. Execution constraints: simulated shorting/margin in portfolio.py (Ch. 13.1.4 operational risk), no live trades yet.
2. Establish Research Goals: Why backtest (Ch. 3.1 hypothesis validation, 3.2 biases avoidance); metrics: Sharpe (Ch. 12.2.2 >1.0 target), hit rate (Ch. 11.1.1 >55%), drawdowns (Ch. 12.2.3 < -5% max).

**Phase II – Successful Backtesting**
1. Bias Control: Optimisation bias → walk-forward validation (Ch. 16.2.1 on /data subsets); Look-ahead → strict timestamp indexing in data_handler_sqlite.py; Survivorship → include all /data symbols (no delisting filter, Ch. 3.2.3); Cognitive → automate reporting in backtest.py output_summary_stats (Ch. 12.1.1), no manual tweaks.
2. Market/Exchange: Order types (market/limit/stop in execution.py Ch. 3.3.1); price consolidation in data_cleaner.py for fragmented minute data (Ch. 8.1.2 instruments); shorting constraints in portfolio.py (sim borrow Ch. 3.3.4); forex ECN sim in execution (placeholder spreads/liquidity Ch. 3.3.3).
3. Transaction Costs: Commission (0.01% fixed in execution.py Ch. 3.4.1); slippage (tick-based sim in simulated fills Ch. 3.4.2); market impact (size scaling in portfolio update_fill Ch. 3.4.3).
4. Backtest vs Reality: Stress-test out-of-sample /data (e.g., 80% train/20% test split), Monte Carlo on returns in portfolio.py (Ch. 12.2.1); compare sim fills vs live sim (execution.py).

**Phase III – Automated Execution**
1. Backtesting Platforms: Custom event-driven (backtest.py with queue Ch. 14); VSCode integration for iteration (rules IDE support); latency sim (0.1ms in event loop Ch. 4.2.3); Python stack (pandas/numpy/scikit-learn for Ch. 9-11).
2. Execution Environments: Home desktop (low capital rules); VPS sim via latency param in execution_handler; colocation sim (Ch. 4.2.3 low-latency mode).

**Phase IV – Strategy Sourcing**
1. Idea Generation: Textbooks → classical quant (Ch. 5.2.1); Internet → /data trends (Phase V integration); journals → stat arb/ML alpha (Ch. 5.2.3); independent → novel /data factors (e.g., volume/price lags Ch. 11.2.1).
2. Evaluation: Benchmark vs buy-hold on /data AXISBANK (Ch. 12 baseline); validate robustness across /data symbols/timeframes (e.g., HDFCBANK/ICICIBANK pairs Ch. 15.3).
3. Data Acquisition: Unified SQLite schema (securities_master/minute_prices Ch. 7.8); ETL via data_loader.py (batch from /data with validation Ch. 8.5).

**Phase V – Data Platform Development**
1. Environment Setup: Linux preferred (macOS ok); Python ecosystem (NumPy/Pandas/Scikit-Learn/Statsmodels for Ch. 9-11); visualization (Matplotlib/Plotly for Ch. 15.4); broker APIs (ibpy sim in execution.py Ch. 14.3).
2. Data Storage: Master DB SQLite (trading.db Ch. 7.8 schema: securities_master, minute_prices); schema for equities from /data; ETL pipelines in data_loader.py (batch + Ch. 8.5 cleaning).
3. Processing: Classification (markets/instruments/fundamentals Ch. 8.1); support intraday bars/tick (minute from /data Ch.