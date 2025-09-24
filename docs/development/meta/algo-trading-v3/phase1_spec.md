# Phase I SPEC — Trading Systems Foundation for v3

## Problem Statement
Establish the foundational framework for the Algo Trading System v3, defining strategy objectives, asset classes, execution constraints, research goals, and success metrics, using the provided /data minute CSVs as the exclusive data source and SQLite as the DB, ensuring alignment with the book's foundation concepts (Ch. 3-5) and rules/spec.mdc for real-data validation in duckDbData env.

## Scope
- In Scope:
  - Strategy Framework: Objectives: high-frequency intraday trading on /data Indian equities (Ch. 15 focus); asset classes: equities from /data (50+ symbols like AXISBANK, HDFCBANK); execution constraints: simulated shorting/margin in portfolio.py (Ch. 13.1.4 operational risk), no live trades yet.
  - Research Goals: Hypothesis validation via backtesting (Ch. 3.1 why backtest); success metrics: Sharpe ratio (Ch. 12.2.2 >1.0 target), hit rate (Ch. 11.1.1 >55%), drawdowns (Ch. 12.2.3 < -5% max).
  - Integration: Define in DESIGN.md for DDD layers; TASKS.md for atomic steps (e.g., update data_handler_sqlite.py for /data symbols); test-first with real /data load (data_loader.py --dir data --symbols AXISBANK).
- Out of Scope:
  - Advanced Modeling: Defer Ch. 9-11 to Phase VI; focus on foundation only.
  - Live Execution: Simulation only (Ch. 14.2); no IB API (Ch. 14.3) until Phase VIII.
  - External Data: No yfinance/Quandl; only /data CSVs.

## User Personas
- <Foundation Architect>: Defines high-level framework; needs SPEC to outline /data focus, ensuring rules compliance (duckDbData env, no mocks) for v3 foundation with SQLite (Ch. 7.8).
- <Metrics Validator>: Sets research goals; requires metrics definition for testing (e.g., Sharpe on AXISBANK_minute.csv proxy for Ch. 15.1).
- <Compliance Checker>: Ensures foundation aligns with Ch. 3-5 (biases, sourcing, evaluation) per rules, with traceability to full v3.

## User Stories
- As a <Foundation Architect>, I want <a clear strategy framework in v3 SPEC>, so <I define intraday objectives on /data Indian equities, asset classes from /data symbols (e.g., AXISBANK, HDFCBANK), execution constraints (sim shorting), ensuring real-data workflow in duckDbData env with SQLite storage (Ch. 7.8)>; <story links to DESIGN for DDD layers, TASKS for steps like symbol mapping in securities_master>.
- As a <Metrics Validator>, I want <research goals and success metrics in SPEC>, so <I establish why backtest (Ch. 3.1 validation), define Sharpe/hit rate/drawdown targets for /data backtests, with test-first validation on loaded AXISBANK_minute.csv (data_loader.py --validate)>; <metrics ensure Ch. 12.2.2 Sharpe >1.0, Ch. 11.1.1 hit >55% for Ch. 15 strategies>.
- As a <Compliance Checker>, I want <foundation SPEC compliant with rules/spec.mdc>, so <I verify no mocks (real /data/SQLite), test-first (pytest for framework), human Diff Review approval before commits, traceability to Ch. 3-5 (biases/sourcing/evaluation), halting if /data unavailable>.

## Acceptance Criteria
- Given <v3 Phase I in duckDbData env>, When <I generate SPEC.md for foundation>, Then <SPEC defines objectives/assets/constraints/research goals/metrics per story, references real /data load (data_loader.py --dir data --symbols AXISBANK), SQLite schema (Ch. 7.8); all tests exercise real system (e.g., pd.read_csv on AXISBANK_minute.csv), no mocks, 100% coverage>; <output updated .meta/algo-trading-v3/phase1_spec.md, ready for DESIGN/TASKS in next phase>.
- Given <Phase I DESIGN/TASKS from prompt>, When <I execute atomic tasks>, Then <update data_handler_sqlite.py for /data symbols (e.g., add AXISBANK to securities_master), test-first (pytest for load/query), Diff Review with logs/coverage, human approval, commit with template linking to SPEC>; <rules enforced: real data only (no stubs), meta updates (traceability to SPEC/DESIGN/TASKS), no external calls>.
- Given <Phase I completion>, When <I validate foundation>, Then <backtest stub runs on /data minute (python3 -m src.core.backtest with SimpleMA on AXISBANK, no errors), CLI loads /data to SQLite successfully (python3 src/data_loader.py --dir data --symbols HDFCBANK --validate), dashboard shows basic metrics (streamlit run src/dashboard.py); all in duckDbData env, pytest 100% coverage, no mocks, human approval via Diff Review>.

## Constraints
- Performance: <Phase I execution <2min; SQLite setup <10s; data load <1min for 1 symbol (966175 rows AXISBANK); use vectorized pandas (Ch. 8.5), no heavy ops yet.>
- Compliance: <Strict rules/spec.mdc: duckDbData env only (activate before runs), no mocks/stubs (real /data/SQLite), test-first (pytest unit/integration for framework/data load), human approval before commits (Diff Review with logs/coverage), all meta files updated per template (traceability/diff_review/commit_message in .meta/algo-trading-v3/), no external calls (yfinance/IB sim only), halt if real data unavailable, ensure GDPR for /data (anonymize if needed).>
</file_content>