# Technical Design — AlgoTrading v4

## Architecture Context
Build on v3 DDD: Add live sim layer (core/live_sim.py) for event loop; risk module (core/risk.py); ML selector (core/ml_selector.py using scikit-learn). SOLID: ISP for risk interfaces; LSP for strategy compatibility.

## Data Flow
1. Input: Sim feed from DuckDB (streaming queries on partitioned data).
2. Processing: Real-time events → Risk filter → Strategy signals → ML selector → Portfolio update (VaR sizing).
3. Output: Logs/trades to dashboard; alerts for breaches.

## Interfaces
- LiveSimEngine: def run_live(self, symbols: List[str]) → Generator[MarketEvent]
- RiskManager (ABC): def size_position(self, signal: SignalEvent, portfolio: Portfolio) → float  # units
- MLSelector: def select_strategies(self, history: Dict[str, Dict]) → List[Strategy]  # top by metrics

## Database Schema
- Extend ohlcv: Add live_trades (timestamp, symbol, side, size, price, pnl).
- Views: real_time_bars (streaming query for latest minute).

## Error Handling
- Live loop: Heartbeat checks; pause on data gaps >5min.
- Risk: Hard stop if VaR > threshold; log + alert.
- ML: Fallback to rule-based if model fails.

## Observability
- Logs: Real-time signal/risk events; Prometheus for latency/PnL.
- Metrics: Live Sharpe, max drawdown; ML accuracy.

## Performance
- Complexity: Streaming O(1) per bar; ML train <1min on 1k backtests.
- Caching: In-memory for recent bars; DuckDB for history.