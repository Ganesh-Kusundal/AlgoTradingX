# Technical Design — Algo Trading System Implementation

## Architecture Context
The system is an event-driven algorithmic trading platform built in Python, following DDD (Domain-Driven Design) principles. It separates concerns into layers: Domain (core trading logic), Application (orchestration and services), Infrastructure (data access, external APIs), and Presentation (CLI and Streamlit UI). This ensures loose coupling and high cohesion.

- **Domain Layer**: Core entities like Events, Strategies, Portfolio, and Signals. Uses abstract base classes (ABCs) for extensibility.
- **Application Layer**: Backtest engine, optimization service, and CLI commands to orchestrate workflows.
- **Infrastructure Layer**: Data handlers (e.g., CSV for historical, API for live), execution handlers (e.g., simulated IB API).
- **Presentation Layer**: CLI for backtesting/optimization, Streamlit for visualization.

The event-driven core uses a queue-based system to process MarketEvents → SignalEvents → OrderEvents → FillEvents, enabling realistic simulation without lookahead bias. SOLID principles are applied:
- **Single Responsibility**: Each class (e.g., Strategy, Portfolio) handles one concern.
- **Open-Closed**: ABCs allow extension without modification (e.g., add new strategies).
- **Liskov Substitution**: Subclasses (e.g., HistoricCSVDataHandler) replace base classes seamlessly.
- **Interface Segregation**: Narrow interfaces for DataHandler, ExecutionHandler.
- **Dependency Inversion**: High-level modules depend on abstractions (e.g., Backtest uses DataHandler ABC).

Design Patterns:
- **Observer**: Event queue notifies components (Strategy, Portfolio) of new events.
- **Strategy**: Interchangeable strategies (e.g., MovingAverageCrossoverStrategy).
- **Factory**: Backtest factory creates instances based on parameters.
- **Command**: CLI commands encapsulate actions (e.g., run-backtest, optimize-strategy).

## Data Flow
1. **Input**: 
   - Historical data from CSV files (Yahoo/Quandl format) or real-time via brokerage API (e.g., Dhan API v2).
   - Parameters for strategies (e.g., MA windows, z-score thresholds) via CLI args or config.
   - Real data validation: All inputs must be fetched from live sources; no mocks.

2. **Processing**:
   - Event loop in Backtest engine processes events sequentially.
   - DataHandler feeds MarketEvents with OHLCV bars.
   - Strategy generates SignalEvents based on bars and parameters.
   - Portfolio processes signals to create OrderEvents, applies risk (Kelly Criterion, VaR checks).
   - ExecutionHandler simulates/handles orders, generates FillEvents.
   - Optimization: GridSearchCV over parameters, using k-fold CV on historical data.

3. **Output**:
   - Backtest results: CSV with equity curve, returns, drawdowns, Sharpe ratio.
   - Streamlit dashboard: Interactive plots (equity curve, heatmaps for param sensitivity).
   - CLI output: Metrics like total return, CAGR, max DD, VaR.
   - Logs: Event logs for signals, orders, fills.

## Interfaces
- **Function signatures** (e.g., Strategy.calculate_signals() → list[SignalEvent]):
  - DataHandler.update_bars() → yields MarketEvent.
  - Strategy.calculate_signals(event) → yields SignalEvent.
  - Portfolio.update_signal(signal) → yields OrderEvent.
  - ExecutionHandler.execute_order(order) → yields FillEvent.
  - Backtest.simulate_trading() → dict[metrics: value].

- **API endpoints** (for future extension):
  - POST /api/backtest: Run backtest with JSON params {strategy: str, params: dict} → JSON {metrics: dict}.
  - GET /api/optimize: Optimize strategy params → JSON {best_params: dict, cv_scores: list}.
  - (Simulated for now; use FastAPI for real implementation.)

- **CLI commands** (using Click library):
  - `algo-trading backtest --strategy moving-average --params '{"short_window": 100, "long_window": 400}' --data-dir ./data`
  - `algo-trading optimize --strategy mean-reversion --param-grid '{"ols_window": [50,100], "z_high": [2,3]}' --output ./output`
  - `algo-trading dashboard --backtest-file ./output/equity.csv --port 8501`

## Database Schema
- No persistent DB required for core backtesting (in-memory pandas DataFrames suffice for simulation).
- For production/live: Use DuckDB for lightweight, in-process SQL analytics on historical data.
  - Table `trades` (id: int, timestamp: datetime, symbol: str, side: str, quantity: float, price: float, pnl: float, strategy: str).
  - Table `metrics` (id: int, backtest_id: int, sharpe: float, max_dd: float, total_return: float).
  - Table `events` (id: int, timestamp: datetime, type: str, data: json) for logging signals/orders/fills.

## Error Handling
- Graceful handling of missing data: Pad forward in DataHandler; log warnings.
- API rate limits: Implement exponential backoff for data fetches (e.g., Quandl/Yahoo).
- Invalid params: Validate inputs in CLI; raise ValueError with user-friendly messages.
- Simulation errors: Catch FillEvent failures, log, and continue (e.g., insufficient liquidity simulation).

## Observability
- Logs: Use Python's logging module; log levels for INFO (events), WARNING (data issues), ERROR (failures).
- Metrics: Compute and log Sharpe, drawdown, VaR per backtest; export to CSV/JSON.
- Monitoring: Streamlit dashboard tracks real-time metrics if live mode; console output for CLI.

## Performance
- Complexity: Event loop O(n) per event type; optimization O(grid_size * backtest_time) – limit grid to 5^3=125 for <1hr runs.
- Caching: Cache strategy signals in memory; use pandas vectorization for OLS/z-score calcs.
- Scalability: Parallelize grid search with multiprocessing for param combos; target <5min per backtest on daily data.