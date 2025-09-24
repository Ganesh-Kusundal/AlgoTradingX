# Feature Specification — AlgoTrading v4

## Problem Statement
v3 provides robust backtesting and optimization; v4 extends to simulated live trading with real-time data feeds, advanced risk management, and ML-based strategy selection for production-like deployment.

## Scope
- In Scope: Simulated live event loop, risk modules (VaR, position sizing), ML strategy selector, API mocks for future live.
- Out of Scope: Real broker integrations (Dhan/IB), cloud deployment.

## User Personas
- Live Trader: Needs real-time signals and risk controls for intraday execution.
- Risk Manager: Requires VaR/Kelly sizing to limit drawdowns.
- ML Analyst: Wants automated strategy selection based on historical performance.

## User Stories
- As a Live Trader, I want a real-time event loop processing minute bars, so that strategies generate signals in <1s.
- As a Risk Manager, I want VaR-based position sizing, so that max drawdown <5%.
- As an ML Analyst, I want a selector choosing top strategies by Sharpe, so that portfolio diversifies automatically.

## Acceptance Criteria
- Given live sim feed, when processing bars, then signals generated <1s latency.
- Given portfolio, when applying VaR, then positions sized to <5% risk.
- Given 5 strategies, when selecting via ML, then top 3 chosen with >1 Sharpe.
- All: Real data sim; 100% coverage; no lookahead.

## Constraints
- Performance: Real-time <1s; sim backtests <2min.
- Compliance: Simulated only; log all trades; risk limits enforced.
- Environment: Local DuckDB for sim data; no real APIs.