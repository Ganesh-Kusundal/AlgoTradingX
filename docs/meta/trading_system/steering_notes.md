# Steering Notes

## Coding Conventions
- `snake_case` for variables and functions.
- `PascalCase` for classes.
- Type hints are required for all function signatures.

## Tech Choices
- **Database**: DuckDB for persistence.
- **Data Format**: Parquet for historical market data.
- **Broker**: Simulated broker for backtesting and paper trading.
- **Event Bus**: In-memory event bus for inter-component communication.

## Do / Don’t
- **DO**: Follow SOLID principles and Domain-Driven Design.
- **DO**: Write tests before or alongside implementation.
- **DO**: Use real data for all testing; no mocks.
- **DON'T**: Hardcode secrets or configuration values.

## Glossary
- **`Signal`**: A trigger for a trading action (BUY/SELL).
- **`Event`**: A message indicating a state change in the system.
- **`Entity`**: A domain object with a unique identity.
- **`Value Object`**: An immutable domain object without a unique identity.

## Open Decisions
- [ ] Finalize the specific parameters for the `SRVolumeSpikeStrategy`.
