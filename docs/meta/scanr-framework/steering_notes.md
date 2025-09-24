# Steering Notes

## Coding Conventions
- snake_case for vars, PascalCase for classes.

## Tech Choices
- DB: DuckDB
- Broker: Dhan API v2

## Do / Don’t
- Prefer composition
- Do not hardcode secrets

## Glossary
- Signal = buy/sell trigger
- Zone = supply-demand region
- Breakout = price exceeding previous resistance
- CPR = Central Pivot Range
- Relative Volume = volume compared to average

## Open Decisions
- [ ] Exact thresholds for scanners (e.g., breakout buffer)
- [ ] Historical average for relative volume (e.g., 5-day)