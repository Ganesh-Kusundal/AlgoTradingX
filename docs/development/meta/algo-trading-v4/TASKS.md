# Task Plan — AlgoTrading v4

## Phase 1: Live Simulation Layer

### Task 1: Implement Real-Time Event Loop
- Goal: Sim live feed from DuckDB for minute bars.
- Dependencies: v3 data pipeline.
- Changes: New src/core/live_sim.py; integrate with event.py.
- Tests: Sim 1-hour loop on AXISBANK; assert events generated.
- Commands: python -m src.core.live_sim --symbols AXISBANK --duration 1h
- Exit Criteria: <1s latency; 100% event coverage.
- Risks: Query streaming perf.

### Task 2: Add Streaming Queries to DuckDB
- Goal: Continuous bar queries partitioned by time.
- Dependencies: Task 1.
- Changes: src/database/live_query.py.
- Tests: Stream 1000 bars; verify timestamps sequential.
- Commands: pytest tests/database/test_live_query.py -m real_data
- Exit Criteria: No gaps; <100ms per bar.
- Risks: Connection pooling.

### Task 3: Integrate Live Loop with Strategies
- Goal: Feed live events to v3 strategies.
- Dependencies: Tasks 1-2.
- Changes: Update src/core/strategy_framework.py.
- Tests: Live sim generates signals on MA crossover.
- Commands: python scripts/run_live_sim.py
- Exit Criteria: Signals match backtest.
- Risks: Timing desync.

## Phase 2: Risk Management

### Task 1: Design VaR Calculator
- Goal: Historical VaR for position sizing.
- Dependencies: Phase 1.
- Changes: src/core/risk.py with ABC.
- Tests: VaR on sample PnL; assert <5% risk.
- Commands: pytest tests/core/test_risk.py
- Exit Criteria: Integrates with portfolio.py.
- Risks: Distribution assumptions.

### Task 2: Implement Kelly Sizing
- Goal: Dynamic position based on edge.
- Dependencies: Task 1.
- Changes: Extend risk.py.
- Tests: Kelly sizes correctly on win rate >50%.
- Commands: pytest -m real_data
- Exit Criteria: Reduces drawdown in sim.
- Risks: Over-optimization.

### Task 3: Risk Filter for Signals
- Goal: Apply filters before execution.
- Dependencies: Tasks 1-2.
- Changes: src/core/execution.py.
- Tests: Reject high-risk signals.
- Commands: End-to-end live sim.
- Exit Criteria: Max risk enforced.
- Risks: False negatives.

## Phase 3: ML Strategy Selection

### Task 1: Build Strategy Performance History
- Goal: Store backtest metrics in DB.
- Dependencies: v3 optimizer.
- Changes: src/core/history.py; DB extension.
- Tests: Log 5 strategies; query metrics.
- Commands: python -m src.core.history --run-backtests
- Exit Criteria: History query <1s.
- Risks: Data volume.

### Task 2: Implement ML Selector
- Goal: Scikit-learn model to rank strategies.
- Dependencies: Task 1.
- Changes: src/core/ml_selector.py (RandomForestClassifier on Sharpe/vol).
- Tests: Select top 3; accuracy >80% on holdout.
- Commands: pytest tests/core/test_ml_selector.py
- Exit Criteria: Diversified portfolio.
- Risks: Model overfitting.

### Task 3: Integrate ML with Live Loop
- Goal: Dynamic strategy switching.
- Dependencies: Tasks 1-2.
- Changes: Update live_sim.py.
- Tests: Switch strategies mid-sim.
- Commands: Full live sim with ML.
- Exit Criteria: Improved live PnL.
- Risks: Switching latency.

### Task 4: Update Dashboard for v4
- Goal: Visualize live trades, ML selections.
- Dependencies: Phase 3.
- Changes: Extend src/dashboard.py.
- Tests: Real-time updates.
- Commands: streamlit run src/dashboard.py
- Exit Criteria: Shows VaR, selections.
- Risks: UI perf with live data.