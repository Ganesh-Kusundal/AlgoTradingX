# Task Plan — Algo Trading System v2: Full Book Implementation

## Task 1: Enhance Project Structure for v2
- Goal: Update structure to support full book features (e.g., MySQL integration, advanced data handlers); add subdirs for mysql, live, hft.
- Changes:
  - Create `.meta/algo-trading-system-v2/src/mysql/` for ORM/models.
  - Add `.meta/algo-trading-system-v2/scripts/mysql_setup.py` for schema migration.
  - Extend `src/core/` with IBLiveExecutionHandler.
- Tests:
  - Unit test: Verify new dir structure and mysql_setup.py runs without errors (mock MySQL connection).
  - Integration test: Run mock MySQL init to ensure schema creation.
- Commands:
  - `python .meta/algo-trading-system-v2/scripts/mysql_setup.py --init-schema`
- Exit Criteria:
  - Structure updated; mysql_setup.py creates tables (validate with real MySQL dump).
- Risks:
  - MySQL dependency: Ensure Docker/MySQL available for local testing.

## Task 2: Implement MySQL Securities Master (Ch. 7.8)
- Goal: Add full MySQL integration for securities master with ORM (SQLAlchemy).
- Changes:
  - Create `src/mysql/models.py`: Define SecuritiesMaster, DailyPrice models.
  - Create `src/mysql/session.py`: Session management for queries.
  - Extend DataHandler ABC with MySQLDataHandler subclass (query by symbol/date).
  - Update data_loader.py to support MySQL load (e.g., --mysql-table eod_equities).
- Tests:
  - Functional test: Insert real AAPL data via ORM; query and assert DataFrame matches CSV (Ch. 7.8 schema).
  - Integration test: Backtest with MySQL source; verify bars loaded correctly.
- Commands:
  - `python src/mysql/setup.py --create-db trading_db`
  - `python -m src.cli backtest --strategy ma-crossover --data-source mysql --mysql-db trading_db`
- Exit Criteria:
  - MySQL queries return correct EOD data; backtest runs with MySQL (Sharpe ~0.7 for AAPL).
- Risks:
  - Connection issues: Use env vars for credentials; test with local MySQL.

## Task 3: Advanced Data Processing and Cleaning (Ch. 8)
- Goal: Implement full data cleaning for weekly/monthly/intraday/tick (Ch. 8.2-8.5); handle continuous futures, outliers.
- Changes:
  - Update DataHandler: Add methods for frequency conversion (daily→weekly via resample), continuous futures stitching.
  - Add `src/core/data_cleaner.py`: Outlier detection (>5 std dev), forward-fill NaNs, validation logs.
  - Integrate in data_loader.py: --clean-mode full (handles book cleaning examples).
- Tests:
  - Unit test: Clean synthetic intraday data with outliers; assert cleaned DataFrame has no >5 std dev points.
  - Functional test: Load real tick data snippet; verify continuous futures stitch (e.g., no gaps).
- Commands:
  - `python src/data_loader.py --symbol AAPL --start 2020-01-01 --end 2020-01-31 --clean-mode full --freq weekly`
- Exit Criteria:
  - Cleaning passes on real 1-month intraday data; resampled weekly data matches manual calc.
- Risks:
  - Data quality: Real sources may have gaps; ensure forward-fill doesn't introduce bias (log warnings).

## Task 4: Full Statistical Learning Toolkit (Ch. 9)
- Goal: Implement all models from Ch. 9 (regression, classification, supervised/unsupervised).
- Changes:
  - Create `src/modeling/stats_learning.py`: Classes for Linear/Logistic Regression, SVM, Trees/RF, PCA.
  - Add to strategies: e.g., LinearRegressionStrategy for prediction/inference.
  - Support parametric/non-parametric (e.g., polynomial degree as param).
- Tests:
  - Unit test: Fit logistic regression on real S&P500 data (Ch. 9.2.2); assert coefficients reasonable.
  - Acceptance test: Run strategy with RF classifier; verify predictions on holdout data.
- Commands:
  - `python src/modeling/test_regression.py --model logistic --data ./data/sp500.csv`
- Exit Criteria:
  - All Ch. 9 models fit/train on real data; predictions match book examples (e.g., Ch. 9.2.1 regression R^2 >0.5 on sample).
- Risks:
  - Model convergence: Handle non-convergence in tests (e.g., small datasets); use real data subsets.

## Task 5: Complete Time Series Analysis (Ch. 10)
- Goal: Add ADF, Hurst, cointegration tests for mean reversion/stationarity.
- Changes:
  - Create `src/modeling/time_series.py`: ADFTest, HurstExponent, CADF classes.
  - Integrate in mean_reversion.py: Use ADF for stationarity check before signals.
  - Add CLI flag --test-stationarity for pre-backtest validation.
- Tests:
  - Unit test: ADF on real stationary/non-stationary series (e.g., random walk vs. mean-revert); assert p-values correct.
  - Integration test: Pairs strategy only trades if CADF confirms cointegration (Ch. 10.3.1).
- Commands:
  - `python -m src.cli backtest --strategy mean-reversion --params {...} --test-stationarity`
- Exit Criteria:
  - ADF rejects null for mean-reverting pairs (p<0.05 on AREX/WLL); Hurst ~0.5 for reversion.
- Risks:
  - Statistical power: Short real data may fail tests; use book data ranges for validation.

## Task 6: Enhanced Forecasting with All Models (Ch. 11)
- Goal: Implement all classifiers (logistic, discriminant, SVM, trees, PCA); full S&P index prediction.
- Changes:
  - Extend `src/modeling/forecasting.py`: Add LDA/QDA, SVM, RF, PCA forecasters.
  - Update forecasting strategy: Ensemble predictions (e.g., majority vote from all models).
  - CLI --model-type {logistic,svm,rf,pca} for selection.
- Tests:
  - Functional test: Train ensemble on real S&P500 (2001-2005, Ch. 11.4); assert hit rate ~51-60% as per book results.
  - Acceptance test: Backtest with PCA (Ch. 11.3.5); verify reduced features improve out-of-sample.
- Commands:
  - `python -m src.cli backtest --strategy forecasting --params '{"model":"svm"}' --data-dir ./data`
- Exit Criteria:
  - All models match book (e.g., logistic hit rate 0.511 on S&P500); ensemble Sharpe > single model.
- Risks:
  - Overfitting: Use k-fold CV in tests; validate on book holdout (2005 data).

## Task 7: Advanced Performance Measurement (Ch. 12)
- Goal: Implement full trade analysis, returns/risk/drawdown metrics with real data.
- Changes:
  - Extend Portfolio: Add trade-level tracking (win/loss, avg PnL); full Ch. 12.2 metrics (returns analysis, risk/reward, drawdowns).
  - Update output_summary_stats: Include trade stats (e.g., win rate from Ch. 12.1.1).
  - Dashboard: Add trade analysis tab with histograms (e.g., PnL distribution).
- Tests:
  - Unit test: Compute drawdown on real equity curve (AAPL MA); assert max DD ~2.56% for book period.
  - Integration test: Backtest outputs match book (e.g., Ch. 12.2.3 drawdown duration for MA strategy).
- Commands:
  - `python -m src.cli backtest --strategy ma-crossover --params {...} --metrics full`
- Exit Criteria:
  - Metrics match book examples (e.g., MA drawdown 2.56% on 1990-2002); trade analysis logs win/loss correctly.
- Risks:
  - Metric accuracy: Validate calculations against book formulas (e.g., Sharpe with 252 periods).

## Task 8: Complete Risk and Money Management (Ch. 13)
- Goal: Full implementation of all risk sources, Kelly, VaR with real historical data.
- Changes:
  - Portfolio: Add all Ch. 13.1 risks (strategy/portfolio/counterparty/operational); enhanced Kelly with real rf rate.
  - Add RiskManager class: Counterparty simulation (e.g., slippage model), operational checks (e.g., position limits).
  - CLI --risk-model full for all Ch. 13 features.
- Tests:
  - Unit test: Kelly on real returns (e.g., S&P500 excess mu=0.001, sigma=0.02 → f~2.5); VaR on historical (95% <10% capital).
  - Acceptance test: Backtest with full risk; assert no >5x leverage, VaR logged per run.
- Commands:
  - `python -m src.cli backtest --strategy mr --params {...} --risk full`
- Exit Criteria:
  - All Ch. 13 risks simulated (e.g., slippage in execution); Kelly/VaR match book calcs on real data.
- Risks:
  - Risk over-simulation: Ensure doesn't block valid trades; test with book examples (Ch. 13.4 advantages/disadvantages).

## Task 9: Full Event-Driven Engine with Live IB (Ch. 14)
- Goal: Complete IB live execution; add colocation simulation for HFT (Ch. 4.2.3).
- Changes:
  - Create `src/execution/ib_live.py`: Full ibpy integration (Contract/Order placement, error/reply handlers).
  - Extend ExecutionHandler ABC with IBLiveExecutionHandler.
  - Add HFT mode: Simulate low-latency (<1ms events) with asyncio for concurrent IB calls.
  - CLI --mode live --ib-config '{"host":"localhost","port":7497}'.
- Tests:
  - Integration test: Mock IB TWS; assert OrderEvent → FillEvent flow; verify no duplicates (Ch. 14.3).
  - Functional test: Paper trade simulation with real IB connection (use test account); log fills.
- Commands:
  - `python -m src.cli live --strategy ma-crossover --ib-config '{"host":"localhost","port":7497}' --params {...}`
- Exit Criteria:
  - Live sim executes orders via ibpy; HFT mode processes 1000 events <1s; matches book execution (Ch. 14.3).
- Risks:
  - IB API stability: Test with demo account; handle disconnects/retries.

## Task 10: Implement All Trading Strategies (Ch. 15)
- Goal: Add all book strategies with plotting (Ch. 15.4).
- Changes:
  - Create strategies for S&P forecasting (Ch. 11.4 integrated), all Ch. 15 examples (MA, forecasting trade, pairs).
  - Add `src/visualization/plot_performance.py`: Equity curves, returns, drawdowns (Ch. 15.4).
  - CLI --plot-performance --backtest-file equity.csv.
- Tests:
  - Acceptance test: Run all strategies on real data; assert outputs match book (e.g., MA equity curve shape from Ch. 15.1).
  - Functional test: Plotting generates figures without errors on sample CSV.
- Commands:
  - `python -m src.cli backtest --strategy sp-forecasting --params '{"model":"rf"}' --data-dir ./data`
  - `python src/visualization/plot_performance.py --file equity.csv`
- Exit Criteria:
  - All Ch. 15 strategies implemented; plots match book figures (e.g., Ch. 15.4 performance plots).
- Risks:
  - Strategy fidelity: Ensure params match book (e.g., MA 100/400 windows); validate with exact data.

## Task 11: Strategy Optimization (Ch. 16)
- Goal: Full parameter optimization with CV/grid search on real data; intraday pairs (Ch. 16.3.1).
- Changes:
  - Enhance CLI optimize: Full GridSearchCV with k-fold; support all strategies.
  - Add visualization: Heatmaps for param sensitivity (Ch. 16.3.3).
  - Integrate book optimization (cross-validation Ch. 16.2.1, grid search Ch. 16.2.2).
- Tests:
  - Unit test: Grid search on real S&P500 data; assert best params yield >book baseline (e.g., Sharpe >1 for optimized pairs).
  - Performance test: 5^3 grid on 1-year intraday <30min.
- Commands:
  - `python -m src.cli optimize --strategy pairs --param-grid '{"ols_window":[50,100,200],"z_high":[2,3,4],"z_low":[0.5,1,1.5]}' --data-dir ./data --cv 10`
- Exit Criteria:
  - Optimization matches book (e.g., Ch. 16.3.1 pairs optimization: best Sharpe 3.71 on AREX/WLL); heatmaps visualize.
- Risks:
  - Compute time: Limit grid size; use multiprocessing (tested <1hr for 125 combos).

## Task 12: End-to-End Testing and Book Validation
- Goal: Validate entire system against all book examples with real data; ensure no biases (Ch. 3).
- Changes:
  - Expand tests: Cover all Ch. 3-16 elements (e.g., no lookahead in events, survivorship via real data).
  - Run full book validations: MA (Ch. 15.1), forecasting (Ch. 11.4 hit rate ~51%), pairs (Ch. 15.3 Sharpe 3.71).
  - Add CI script: GitHub Actions with real yfinance fetches.
- Tests:
  - Acceptance test: Full runs for all strategies; assert metrics within 5% of book (e.g., MA drawdown 2.56% Ch. 15.1).
  - Integration test: MySQL + live IB sim; no errors in 100-event flow.
- Commands:
  - `pytest tests/ --cov=src --cov-report=html` (all pass >90% coverage).
  - `./scripts/validate_book_examples.sh` (runs all book tests).
- Exit Criteria:
  - 100% book alignment; all tests pass on real data; CI green.
- Risks:
  - Book data availability: Use yfinance for exact ranges (e.g., 2001-2005 S&P for Ch. 11.4); log variances.