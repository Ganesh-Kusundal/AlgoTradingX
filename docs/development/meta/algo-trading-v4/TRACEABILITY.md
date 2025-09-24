# Traceability Matrix

| User Story | Acceptance Criteria | Design Element | Task ID | Test Case | Commit |
|------------|---------------------|----------------|---------|-----------|--------|
| Real-time signals | <1s latency | LiveSimEngine, streaming | Phase1-T1, T3 | tests/core/test_live_sim.py (real_data) | Pending |
| VaR sizing | <5% risk | RiskManager ABC | Phase2-T1, T2 | tests/core/test_risk.py | Pending |
| ML selection | Top 3 by Sharpe | MLSelector | Phase3-T2, T3 | tests/core/test_ml_selector.py | Pending |
| Risk filter | Reject high-risk | Execution filter | Phase2-T3 | tests/integration/test_live_risk.py | Pending |
| History logging | Query <1s | History module | Phase3-T1 | tests/core/test_history.py | Pending |
| Dashboard updates | Real-time viz | Extended dashboard | Phase3-T4 | tests/presentation/test_dashboard.py | Pending |

Updated post-phase completion.