# Task Plan — Algo Trading System Implementation

## Task 1: Set Up Project Structure and Environment
- Goal: Create the basic file structure under `.meta/algo-trading-system/` and ensure the `duckDbData` conda environment is active and properly configured.
- Changes:
  - Created directories: `.meta/algo-trading-system/src/`, `.meta/algo-trading-system/data/`, `.meta/algo-trading-system/tests/`.
  - Initialized git repository if not exists.
  - Installed required packages in `duckDbData` env: pandas, numpy, scikit-learn, matplotlib, streamlit, click, statsmodels, ibpy (for IB simulation).
- Tests:
  - Unit test: Verify environment activation script works (e.g., `conda activate duckDbData`).
  - Integration test: Run `conda list` in env and assert required packages are installed.
- Commands:
  - `conda activate duckDbData`
  - `pip install pandas numpy scikit-learn matplotlib streamlit click statsmodels ibpy`
- Exit Criteria:
  - Directory structure matches spec; packages installed without errors.
- Risks:
  - Environment conflicts: If env not found, user may need to create it manually.

## Task 2: Implement Event-Driven Core Components
- Goal: Develop the base classes for Event, DataHandler, Strategy, Portfolio, ExecutionHandler, and Backtest using ABCs for extensibility.
- Changes:
  - Created `src/core/event.py` with Event subclasses (MarketEvent, SignalEvent, OrderEvent, FillEvent).
  - Created `src/core/data_handler.py` with DataHandler ABC and HistoricCSVDataHandler subclass.
  - Created `src/core/strategy.py` with Strategy ABC.
  - Created `src/core/portfolio.py` with Portfolio class (basic position/holdings tracking).
  - Created `src/core/execution.py` with ExecutionHandler ABC and SimulatedExecutionHandler.
  - Created `src/core/backtest.py` with Backtest class for event loop.
- Tests:
  - Unit test: Validate Event creation and type checking.
  - Integration test: Run a minimal backtest with dummy data to ensure event queue processes without errors (use real CSV snippet for validation).
- Commands:
  - `python -m pytest tests/test_core.py` (create test file with assertions on event flow).
- Exit Criteria:
  - All classes pass unit tests; minimal backtest runs end-to-end with no lookahead bias.
- Risks:
  - Event queue deadlocks: Ensure queue handling is thread-safe if parallelized later.

## Task 3: Implement Data Ingestion and Validation
- Goal: Build data loading from CSV (historical) and API (live simulation) with real data validation.
- Changes:
  - Extend DataHandler to support Yahoo Finance CSV import with OHLCV parsing and forward-fill for missing data.
  - Add real-time simulation mode using a mock API fetch (e.g., from yfinance library for live prices).
  - Implement data validation: Check for NaNs, outliers (e.g., >5 std dev), and log issues.
- Tests:
  - Functional test: Load sample real CSV (e.g., AAPL from Yahoo) and assert DataFrame shape, no NaNs, and correct parsing.
  - Integration test: Simulate live feed by yielding bars sequentially; verify no lookahead (e.g., future data not accessible).
- Commands:
  - `python src/data_loader.py --file ./data/aapl.csv --validate` (CLI to test loading).
- Exit Criteria:
  - Data loads correctly; validation passes on real dataset (e.g., 1-year AAPL daily data).
- Risks:
  - Data format inconsistencies: Handle varying CSV formats from sources like Quandl.

## Task 4: Develop Core Strategies
- Goal: Implement book-inspired strategies with parameter support (e.g., MA Crossover, Mean Reversion).
- Changes:
  - Created `src/strategies/ma_crossover.py`: Subclass Strategy for moving average signals.
  - Created `src/strategies/mean_reversion.py`: Subclass for OLS-based pairs trading with z-score thresholds.
  - Add parameter dict support (e.g., short_window, long_window for MA; ols_window, z_high/low for MR).
- Tests:
  - Unit test: For MA strategy, assert signals generated when short MA crosses long MA on synthetic data (use real historical snippet for validation).
  - Acceptance test: Run full backtest on real data; verify signals match expected for given params.
- Commands:
  - `python src/strategies/test_ma.py --params '{"short_window":100,"long_window":400}'`
- Exit Criteria:
  - Strategies generate correct SignalEvents; backtest produces expected equity curve on sample data.
- Risks:
  - Overfitting in params: Mitigated by using cross-validation in next task.

## Task 5: Build CLI Interface
- Goal: Expose backtesting and optimization via CLI using Click for user-friendly commands.
- Changes:
  - Created `src/cli.py`: Use @click.command for 'backtest' (run simulation) and 'optimize' (grid search).
  - Integrate with Backtest class: Parse args for strategy, params, data-dir; output CSV with metrics.
  - Add logging for commands (e.g., progress, errors).
- Tests:
  - Integration test: `algo-trading backtest --strategy ma-crossover --params '{"short":100,"long":400}' --data-dir ./data` runs without errors and produces CSV.
  - Functional test: Verify CLI arg parsing and output format.
- Commands:
  - Define in cli.py; test with `pytest tests/test_cli.py`.
- Exit Criteria:
  - CLI runs backtest/optimization with real data; outputs valid CSV; handles invalid args gracefully.
- Risks:
  - Arg parsing errors: Use Click's validation features.

## Task 6: Implement Streamlit Dashboard
- Goal: Create an interactive UI for visualizing backtest results and param sensitivity.
- Changes:
  - Created `src/dashboard.py`: Use Streamlit to load CSV, plot equity curve, returns, drawdowns, heatmaps.
  - Add pages/tabs: Overview (metrics), Plots (curves/heatmaps), Param Sensitivity (grid visuals).
  - Support real data upload via file uploader for ad-hoc analysis.
- Tests:
  - Functional test: Run `streamlit run src/dashboard.py`; manually verify plots load with sample CSV.
  - Unit test: Test plot functions with pandas DataFrames (e.g., assert plot titles match).
- Commands:
  - `streamlit run src/dashboard.py --file ./output/equity.csv`
- Exit Criteria:
  - Dashboard launches, displays interactive charts; heatmaps show param impacts correctly.
- Risks:
  - Plot rendering issues: Ensure Matplotlib/Streamlit compatibility; test on sample data.

## Task 7: Add Risk Management Features
- Goal: Integrate Kelly Criterion for position sizing and VaR for risk assessment.
- Changes:
  - Extend Portfolio to include Kelly calculation (leverage based on excess returns/volatility).
  - Add VaR computation using variance-covariance method on portfolio returns.
  - Update Backtest to apply Kelly in order generation; log VaR per simulation.
- Tests:
  - Unit test: Kelly function returns correct leverage for given mu/sigma (validate against formula).
  - Integration test: Backtest with Kelly applied; assert positions sized < max leverage (e.g., 5x).
- Commands:
  - `algo-trading backtest --strategy mr --params '{"ols_window":100,"z_high":3.0}' --risk kelly`
- Exit Criteria:
  - Kelly sizing applied in simulations; VaR computed and logged; no excessive drawdowns in tests.
- Risks:
  - Kelly over-leverage: Cap at 2x in tests; validate with historical data showing no ruin.

## Task 8: Perform End-to-End Testing and Optimization
- Goal: Run full backtests with real data, optimize params, and validate against book examples.
- Changes:
  - Created test suite for entire system (e.g., pytest for unit/integration).
  - Run grid search on real data (e.g., AAPL for MA strategy); compare to book results.
  - Add logging for real data fetches (e.g., from yfinance for live validation).
- Tests:
  - Acceptance test: Full pipeline from data load → backtest → dashboard; metrics match expected (e.g., Sharpe >1 for optimized params).
  - Performance test: Ensure backtest <5min for 1-year data.
- Commands:
  - `pytest tests/` (all tests pass).
  - `algo-trading optimize --strategy ma-crossover --param-grid '{"short":[50,100],"long":[200,400]}'`
- Exit Criteria:
  - All tests pass; optimization yields expected best params; real data validation confirms no mocks used.
- Risks:
  - Data availability: If real data fetch fails, fallback to cached real data and log.