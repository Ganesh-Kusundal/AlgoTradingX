# Task Plan — Algo Trading System v3: Rules-Driven Master Planner

## Task 1: Set Up v3 Project Structure and Environment
- Goal: Create directory structure under .meta/algo-trading-v3/ and ensure duckDbData env is ready with all packages.
- Changes:
  - Create .meta/algo-trading-v3/ with subdirs for phases (e.g., phase1_foundation/, phase2_backtesting/).
  - Install/verify packages in duckDbData: pandas, numpy, scikit-learn, matplotlib, streamlit, click, statsmodels, ibpy.
- Tests:
  - Unit test: Assert env activation script works (pytest -v test_env_setup.py).
  - Integration test: Run conda list in duckDbData; assert all packages installed.
- Commands:
  - `conda activate duckDbData && conda install -c conda-forge pandas numpy scikit-learn matplotlib streamlit click statsmodels ibpy -y`
  - `mkdir -p .meta/algo-trading-v3/{phase1,phase2,phase3,phase4,phase5,phase6,phase7,phase8,phase9}`
- Exit Criteria:
  - Directory structure exists; packages installed (no errors); test passes 100% coverage.
- Risks:
  - Conda env issues: If duckDbData not found, create with `conda create -n duckDbData python=3.9 -y`; halt if install fails.

## Task 2: Phase I - Trading Systems Foundation SPEC and DESIGN
- Goal: Generate SPEC.md and DESIGN.md for Phase I (Foundation) per rules/spec.mdc.
- Changes:
  - Write phase1_spec.md with problem statement, scope (intraday /data equities), user stories (e.g., foundation for Ch. 3-5), AC (e.g., define metrics like Sharpe Ch. 12.2.2).
  - Write phase1_design.md with architecture context (event-driven with /data/SQLite), data flow (load /data to SQLite), interfaces (CLI for phase run).
- Tests:
  - Functional test: Load phase1_spec.md; assert it contains key elements (problem, scope, stories, AC, constraints).
  - Acceptance test: Verify DESIGN.md has DDD layers, /data integration, no external APIs.
- Commands:
  - `python3 scripts/generate_meta.py --phase 1 --type spec` (create script to enforce template).
- Exit Criteria:
  - SPEC/DESIGN files outputted; tests pass; Diff Review prepared with changes/logs.
- Risks:
  - Template adherence: If missing elements, human review rejects; ensure real /data reference (e.g., AXISBANK_minute.csv).

## Task 3: Phase I Execution - Implement Foundation
- Goal: Execute Phase I tasks (define framework, goals) with test-first.
- Changes:
  - Update src/core/strategy.py to include foundation logic (e.g., symbol mapping from /data).
  - Add src/core/risk_manager.py for Ch. 13 placeholders (VaR/Kelly stubs with real /data calc).
- Tests:
  - Unit test: Test strategy framework with real /data load (pytest test_foundation.py -v --cov=100).
  - Integration test: Run data_loader.py --dir data --symbols AXISBANK --validate; assert SQLite has data.
- Commands:
  - `python3 src/data_loader.py --dir data --symbols AXISBANK --validate`
  - `pytest tests/test_phase1.py`
- Exit Criteria:
  - Code passes tests; Diff Review with coverage/logs; human approval; commit with template linking to phase1_spec.md.
- Risks:
  - Data load failure: If /data CSV issues (e.g., format), halt and request clarification per rules.

## Task 4: Phase II - Backtesting SPEC, DESIGN, Execution
- Goal: Implement bias control (Ch. 3), market/exchange (Ch. 3.3), costs (Ch. 3.4), vs reality.
- Changes:
  - Update data_cleaner.py for bias avoidance (no lookahead: strict timestamp filter).
  - Add slippage/commission to execution.py (Ch. 3.4).
  - Extend backtest.py for walk-forward validation (Ch. 16.2.1 on /data subsets).
- Tests:
  - Unit test: Assert no lookahead bias in data_handler_sqlite.py (test timestamps sequential).
  - Functional test: Backtest with costs; verify Sharpe/drawdown (Ch. 12) on AXISBANK subset.
- Commands:
  - `python3 -m src.core.backtest --strategy simple_ma --params '{"short":50,"long":200}'` (test Phase II).
- Exit Criteria:
  - SPEC/DESIGN/TASKS for Phase II generated; tests pass; Diff Review approved; commit updates meta.
- Risks:
  - Bias in data: Test with /data gaps (Ch. 8.5); if survivorship issue (delisted symbols), request /data clarification.

## Task 5: Phase III - Automated Execution SPEC, DESIGN, Execution
- Goal: Enhance event-driven architecture (Ch. 14), execution environments (Ch. 4.2).
- Changes:
  - Update execution.py for order types (market/limit/stop Ch. 3.3.1), slippage sim (Ch. 3.4.2).
  - Add colocation sim in backtest.py (latency param Ch. 4.2.3).
- Tests:
  - Integration test: Full event flow (Market → Signal → Order → Fill) with real /data load; assert no lookahead.
  - Performance test: Backtest latency <0.1ms/event on 100k /data rows.
- Commands:
  - `python3 -m src.core.backtest --phase 3 --symbols HDFCBANK`
- Exit Criteria:
  - Phase III SPEC/DESIGN/TASKS done; tests pass 100%; Diff Review with latency logs; commit.
- Risks:
  - Latency sim accuracy: Validate with /data minute gaps; adjust if >1min gaps affect (Ch. 8.5.2).

## Task 6: Phase IV - Strategy Sourcing SPEC, DESIGN, Execution
- Goal: Source ideas (Ch. 5), evaluate, acquire data.
- Changes:
  - Create src/strategy_sourcing.py: Generate ideas from /data (e.g., lagged volume Ch. 11.2.1).
  - Add benchmark in portfolio.py (buy-hold on /data AXISBANK).
- Tests:
  - Unit test: Sourcing function outputs ideas list from /data (e.g., 10 factors from AXISBANK_minute.csv).
  - Acceptance test: Benchmark vs buy-hold; assert strategy Sharpe > benchmark on /data subset.
- Commands:
  - `python3 src/strategy_sourcing.py --data-dir data --generate-ideas`
- Exit Criteria:
  - Phase IV complete; tests pass; Diff Review; commit with sourcing log.
- Risks:
  - Data quality for sourcing: Use data_cleaner.py validation; if /data insufficient for factors, request clarification.

## Task 7: Phase V - Data Platform SPEC, DESIGN, Execution
- Goal: Environment setup, storage, processing (Ch. 6-8).
- Changes:
  - Update data_loader.py for batch ETL from /data to SQLite (Ch. 7.8, 8.5 cleaning).
  - Add ETL pipeline in scripts/etl_pipeline.py for /data ingestion.
- Tests:
  - Functional test: Load 50 /data symbols to SQLite; assert 5M rows, no errors (Ch. 8.5).
  - Integration test: Query minute bars from SQLite; verify no NaNs (Ch. 8.5).
- Commands:
  - `python3 src/data_loader.py --dir data --symbols all --validate`
  - `python3 scripts/etl_pipeline.py --run-full`
- Exit Criteria:
  - Phase V SPEC/DESIGN/TASKS generated; tests pass; Diff Review with load logs (966175 rows AXISBANK); commit.
- Risks:
  - /data size: 5M rows ok for SQLite; if slow, optimize with indexes (Ch. 7.8).

## Task 8: Phase VI - Modelling & Forecasting SPEC, DESIGN, Execution
- Goal: Implement statistical learning (Ch. 9), time series (Ch. 10), forecasting (Ch. 11).
- Changes:
  - Create src/modeling/modeling.py: Logistic/SVM/RF/PCA (Ch. 11.3), ADF/Hurst/CADF (Ch. 10).
  - Add forecasting ensemble in strategies/forecasting.py (Ch. 11.4 on BANKNIFTY proxy).
- Tests:
  - Unit test: ADF on real /data (p<0.05 for mean reversion Ch. 10.1.1); logistic hit ~51% on AXISBANK subset (11.3.1).
  - Acceptance test: Ensemble forecast on HDFCBANK_minute.csv; assert confusion matrix (11.1.2) accuracy >50%.
- Commands:
  - `python3 src/modeling/test_modeling.py --data-dir data --model logistic`
- Exit Criteria:
  - Phase VI complete; tests pass 100%; Diff Review with model scores; commit.
- Risks:
  - Model convergence: Use statsmodels/sklearn on /data; if non-stationary (Ch. 10.2), log warning.

## Task 9: Phase VII - Performance & Risk Management SPEC, DESIGN, Execution
- Goal: Trade analysis (Ch. 12.1), portfolio/strategy analysis (12.2), risk/money mgmt (Ch. 13).
- Changes:
  - Extend portfolio.py for Ch. 12 metrics (returns/risk/drawdowns); add risk_manager.py for VaR/Kelly (13.3.1/13.2.1).
  - Update dashboard.py for Ch. 12 plots (equity curves 12.2.3, VaR heatmaps).
- Tests:
  - Unit test: VaR calc on real /data returns (Ch. 13.3.1 <5% on AXISBANK); Kelly sizing (13.2.1) >0 on positive excess.
  - Functional test: Full backtest with risk; assert Sharpe >1, max DD < -5% (Ch. 12).
- Commands:
  - `python3 -m src.core.backtest --strategy simple_ma --risk full`
  - `streamlit run src/dashboard.py --metrics risk`
- Exit Criteria:
  - Phase VII SPEC/DESIGN/TASKS done; tests pass; Diff Review with VaR logs; commit.
- Risks:
  - Risk calc accuracy: Validate on /data subsets; if VaR >10%, flag for review (Ch. 13.4).

## Task 10: Phase VIII - Automated Trading Engine SPEC, DESIGN, Execution
- Goal: Event-driven architecture (Ch. 14), execution (Ch. 14.3), strategy modules.
- Changes:
  - Update backtest.py for full event flow (Market → Signal → Order → Fill Ch. 14.2).
  - Extend execution.py for order types/slippage (Ch. 3.3.1/3.4.2); add IBLiveHandler full (ibpy connect Ch. 14.3).
  - Modular strategies in src/strategies/ (MA Ch. 15.1, pairs 15.3, forecasting 15.2).
- Tests:
  - Integration test: End-to-end event flow with real /data load; assert all event types processed without lookahead (Ch. 3.2.2).
  - Acceptance test: Modular strategy plug-in (e.g., switch to pairs, verify signals on HDFCBANK/ICICIBANK Ch. 15.3).
- Commands:
  - `python3 -m src.core.backtest --strategy pairs --symbols HDFCBANK ICICIBANK`
- Exit Criteria:
  - Phase VIII complete; tests pass 100%; Diff Review with event logs; commit.
- Risks:
  - Event queue deadlock: Test with 100k /data events; if queue full, adjust size.

## Task 11: Phase IX - Optimisation SPEC, DESIGN, Execution
- Goal: Parameter opt (Ch. 16.1), model selection (16.2), strategy opt (16.3).
- Changes:
  - Add src/optimization/grid_search.py for grid search (16.2.2) on /data params (e.g., MA windows).
  - Implement walk-forward CV (16.2.1) in backtest.py for overfitting avoidance (16.1.3).
  - Visualize param spaces in dashboard.py (16.3.3 heatmaps).
- Tests:
  - Unit test: Grid search on /data subset; assert best params (e.g., short=50/long=200) yield Sharpe >1.0 (Ch. 16.3.1).
  - Performance test: Full opt on 1-year /data <5min (multiprocessing).
- Commands:
  - `python3 src/optimization/grid_search.py --strategy ma --param-grid '{"short":[40,50,60],"long":[180,200,220]}' --data-dir data`
- Exit Criteria:
  - Phase IX complete; tests pass; Diff Review with opt logs (Sharpe curves); commit.
- Risks:
  - Compute time: Limit grid size; use /data subsets if >5min (Ch. 16.1.2).

## Task 12: Final Deliverables and Validation
- Goal: Ensure all phases complete, tests 100%, meta updated, system ready.
- Changes:
  - Run full pipeline: data_loader.py → backtest.py → dashboard.py; generate final deliverables (event-driven backtester, data platform, strategy library, risk dashboards, opt toolkit).
  - Update README.md with run instructions (e.g., duckDbData env, data load, backtest).
- Tests:
  - Acceptance test: Full end-to-end (load /data → backtest all strategies → dashboard); assert deliverables generated, no errors.
  - Compliance test: Verify all meta files updated, traceability complete, no mocks used.
- Commands:
  - `pytest tests/ --cov=src --cov-report=html` (100% coverage).
  - `python3 scripts/final_validation.py --run-all`
- Exit Criteria:
  - All phases done; tests pass; Diff Review with full logs/coverage; final commit; system ready per rules.
- Risks:
  - Integration failures: Run full pipeline; if data load/backtest fails, revert to last working commit and request clarification.
