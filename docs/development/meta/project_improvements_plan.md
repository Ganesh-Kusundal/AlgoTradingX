# AlgoTrading Project Improvements Implementation Plan

## Overview
This document outlines the implementation plan for the three high-priority recommendations from the architectural review. The plan follows a structured approach: analysis, design, implementation, testing, and documentation. Estimated timeline: 1-2 weeks.

## 1. Fix Data Loading to Include All 100+ Symbols

### Problem Analysis
Current tests show only 2 symbols loaded (AXISBANK, JUBLPHARMA) instead of expected 100+. Potential causes:
- Incomplete data ingestion in loaders (fixed_complete_data_loader.py, improved_data_loader.py)
- Database schema issues preventing full symbol registration
- File path or permission problems in data/ directory
- DuckDB connection limits during bulk loading

### Design
- **Phase 1: Diagnosis** - Create diagnostic script to scan data/ directory, verify parquet files, check database symbol count vs. file count.
- **Phase 2: Enhanced Loader** - Modify data loaders to use multiprocessing for parallel loading, add progress tracking, error handling for individual files.
- **Phase 3: Schema Validation** - Ensure securities_master table properly indexes all symbols; add verification step post-loading.
- **Phase 4: Testing** - Unit tests for loader, integration test loading all symbols, performance test for 100+ symbols.

### Implementation Steps
1. Create `diagnose_data_loading.py` script to identify missing symbols
2. Update `improved_data_loader.py` with:
   - File discovery using glob patterns for all *_minute.parquet
   - Multiprocessing Pool for concurrent loading (max_workers=4)
   - Retry logic for failed files
   - Logging with file-level success/failure
3. Add `verify_full_symbol_load()` function in clean_db_manager.py
4. Create comprehensive test in tests/test_data_loader.py for full load
5. Update CLI command to include --full-load flag

### Success Criteria
- All 100+ parquet files loaded successfully
- get_symbols() returns 100+ symbols
- Load time < 30 minutes for full dataset
- No data loss (record counts match parquet files)

## 2. Add Logging (structlog) and Monitoring (Prometheus/Grafana)

### Problem Analysis
Current logging is basic (print statements, simple logging). No structured logging, metrics collection, or visualization for production monitoring. Missing: error tracking, performance metrics, system health.

### Design
- **Logging**: Use structlog for JSON-formatted, context-aware logs. Integrate with key components (loaders, scanners, backtester).
- **Metrics**: Prometheus client for counters/gauges/histograms (load times, query latency, symbol counts, backtest metrics).
- **Visualization**: Grafana dashboard templates for trading metrics (P&L, drawdown), system metrics (DB connections, load success rate).
- **Integration**: Context manager for log/metric propagation through event-driven system.

### Implementation Steps
1. Add dependencies: `pip install structlog prometheus-client grafana-api-sdk`
2. Create `src/logging_config.py` with structlog setup (JSON renderer, processors for context)
3. Create `src/monitoring.py` with Prometheus metrics:
   - Gauge: active_db_connections, loaded_symbols_count
   - Histogram: query_duration_seconds, load_time_seconds
   - Counter: scanner_signals_generated, backtest_trades_executed
4. Update key modules:
   - clean_db_manager.py: Log query start/end, bind metrics to connection events
   - scanners/*.py: Log signal detection with symbol/timestamp context
   - backtest.py: Track performance metrics, expose to Prometheus
5. Create `expose_metrics.py` FastAPI endpoint on port 8000 for /metrics
6. Setup Grafana:
   - Import dashboard JSON for trading metrics
   - Add panels for load success rate, query latency, symbol coverage
7. Add CLI flag --enable-monitoring to activate

### Success Criteria
- Structured JSON logs with context (symbol, timestamp, strategy)
- Prometheus metrics exposed at http://localhost:8000/metrics
- Grafana dashboard showing real-time system health and trading metrics
- Log aggregation showing 100% event coverage

## 3. Implement Walk-Forward Optimization (Ch. 16.2)

### Problem Analysis
Current optimization uses simple grid search without out-of-sample validation, risking overfitting. Walk-forward analysis (Ch. 16.2) needed for robust strategy validation using expanding/contracting windows on historical data.

### Design
- **Walk-Forward Framework**: Divide data into in-sample (optimization) and out-of-sample (validation) windows. Retrain/validate iteratively.
- **Window Strategy**: Expanding window (train on 1-6mo, validate 1mo) or rolling window (fixed 6mo train, 1mo validate).
- **Integration**: Extend backtest engine to support walk-forward mode with multiple runs.
- **Metrics**: Calculate walk-forward efficiency ratio, stability across windows.

### Implementation Steps
1. Create `src/optimization/walk_forward_optimizer.py`:
   - Class WalkForwardOptimizer with window_size, step_size params
   - Method split_data(symbol, start_date, end_date) → list of (train, test) tuples
   - Method optimize_window(train_data, param_grid) → best_params
   - Method validate_window(test_data, best_params) → performance_metrics
2. Update `src/core/strategy_framework.py` to accept walk_forward=True flag
3. Add `run_walk_forward_backtest()` in backtest.py:
   - Loop through windows, optimize on train, validate on test
   - Aggregate metrics: average Sharpe, max drawdown across windows
4. Create visualization in dashboard.py: walk-forward equity curve, parameter stability plot
5. Add CLI command: `algo-trading optimize-walk-forward --strategy ma --window-months 6 --step-months 1`
6. Integration tests in tests/test_optimization.py for window splitting, parameter stability

### Success Criteria
- Walk-forward analysis completes without overfitting (out-of-sample Sharpe > 70% in-sample)
- Parameter stability across windows (std dev < 20% of mean)
- CLI command generates report with window-by-window results
- Dashboard shows walk-forward performance curves

## Implementation Timeline
- **Week 1**: Data loading fix + diagnostic scripts (Priority 1)
- **Week 1-2**: Logging/Monitoring setup + integration (Priority 2)  
- **Week 2**: Walk-forward optimization framework + testing (Priority 3)

## Dependencies & Environment
- Python 3.10+, duckDbData conda env
- New packages: structlog, prometheus-client, grafana-api-sdk
- Testing: pytest with 100% coverage on new features
- Documentation: Update meta files with implementation details, commit messages per rules

## Risks & Mitigations
- **Data Loading**: If loading fails for specific files, implement per-file retry with exponential backoff
- **Monitoring Overhead**: Limit metric collection to key events; use sampling for high-frequency logs
- **Walk-Forward Complexity**: Start with simple expanding window, add rolling/contracting later

## Success Metrics
- Full symbol loading: 100+ symbols accessible via get_symbols()
- Monitoring: Grafana dashboard live with <1% error rate
- Walk-Forward: Strategy stability score > 0.7 across 12+ windows

This plan provides a clear roadmap for implementing the high-priority improvements. Once approved, we can switch to code mode for execution.