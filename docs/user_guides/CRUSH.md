# CRUSH.md: AlgoTrading Project Guide

## Commands
- Setup: `source .venv/bin/activate && pip install -r requirements.txt`
- Run backtest: `python -m src.backtesting.engine --symbols AXISBANK --strategy ma --params '{"short":50,"long":200}'`
- Test all: `pytest tests/ -m real_data -v --cov=src --cov-report=html`
- Single test: `pytest tests/test_strategy.py::test_ma_crossover -v` (use :: for specific test)
- Benchmark: `make bench`
- Validate DB: `make validate_db`
- No build/lint: Use manual checks; consider adding black/isort/mypy to requirements-dev.txt

## Code Style
- Imports: Prefer absolute (e.g., `from src.core.strategy import Strategy`); group stdlib/third-party/local; no isort enforced—sort manually.
- Formatting: 4-space indentation; no auto-formatter (black absent)—keep lines <88 chars, consistent spacing.
- Typing: Use type hints where possible (e.g., `def load_data(db_path: str) -> pd.DataFrame`); evolving adoption, run mypy on src/ if added.
- Naming: snake_case for functions/variables (e.g., `calculate_signals`); CamelCase for classes (e.g., `MovingAverageStrategy`).
- Error Handling: Use try-except with logging (e.g., `logger.error(f"Error: {e}") ; raise`); provide fallbacks for data ops.
- Docstrings: Google style for classes/functions; include params/returns.

## Key Conventions (from .github/copilot-instructions.md)
- Architecture: DDD layers (src/core domain, src/database infra); SOLID with ABCs (e.g., Strategy base class).
- Data: Real parquets only (data/); DuckDB queries, schema: timestamp,ohlcv,symbol,date; no external fetches.
- Strategies: Subclass Strategy; generate SignalEvent on MarketEvent; e.g., MA crossover in src/strategies/.
- Testing: Test-first, 100% coverage; use real data subsets, markers (real_data, partitioned_data); no mocks/lookahead bias.
- Risk: Kelly/VaR in portfolio.py; target Sharpe >1, drawdown <-5%.
- Commits: Update meta/ DESIGN/TASKS; human review for rules (no mocks, real data only).