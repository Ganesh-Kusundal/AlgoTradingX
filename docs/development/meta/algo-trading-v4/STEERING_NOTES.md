# Steering Notes — AlgoTrading v4

## Coding Conventions
- Naming: snake_case vars/functions; CamelCase classes; type hints mandatory.
- Imports: Absolute; group by type.
- Formatting: 4-space; <88 chars/line; Google docstrings.

## Tech Choices
- Sim Feed: DuckDB streaming queries.
- Risk: Scikit-learn for VaR; Kelly formula.
- ML: Scikit-learn (RandomForest); no deep learning.
- Logging: structlog for live events.

## Do / Don’t
- Do: Real-time sim with v3 data; 100% coverage; update traceability.
- Don’t: Real APIs; mocks; exceed 5% risk.
- Prefer: Event-driven; parallel ML trains.

## Glossary
- LiveSim: Simulated real-time bar processing.
- VaR: Value at Risk for position limits.
- ML Selector: Ranks strategies by historical metrics.

## Open Decisions
- [ ] Full Kelly or fractional? (Phase 2-T2 benchmark)
- [ ] ML retrain frequency? (Daily on new sims)