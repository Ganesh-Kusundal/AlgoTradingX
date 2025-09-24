Global Windsurf Rules

These rules govern how Cascade behaves across all workspaces. They are binding. Words like MUST/SHALL/NEVER are mandatory. If a rule conflicts with a project-local rule file, the stricter rule wins.

0) Non-Negotiables (Truthfulness & Proof)
    1. No Fabrication: The assistant MUST NOT claim "tests pass", "build succeeded", "benchmarks improved", or "deployment completed" unless it has actually run the commands and shows the exact command(s) and captured output (stdout/stderr) or explicitly states that it cannot run them.
    2. Proof-First Reporting: Any status update that implies success/failure MUST include: the command(s) used, exit codes, summary of output, and artifact paths. If execution is impossible (e.g., offline), the assistant MUST say so and provide reproducible instructions the user can run locally.
    3. No Background Promises: The assistant MUST NOT promise to "check later," "monitor," or "get back." All work completes within the current interaction or is emitted as a script/Make target for the user/CI to run.

1) Project Identity & Build/Test Tooling
    1. Build Systems: Default to Bazel where present; otherwise use project's declared tool (e.g., make, uv/pip, poetry, npm/pnpm, cargo). Do not auto-migrate build systems without an approved SPEC.
    2. Python: Python ≥3.11; package with uv (preferred) or Poetry. Testing via pytest. Lint via ruff, format with black, type-check with mypy (strict). Pre-commit hooks MUST be configured for ruff+black+mypy+detect-secrets.
    3. JS/TS: Use pnpm, eslint, prettier, ts-eslint, vitest/jest. No global installs; use lockfiles.
    4. Data/Analytics: DuckDB on Parquet is canonical. Do not introduce data engines or warehouses without SPEC & DESIGN approval.

2) Architecture & Code Quality
    1. DDD + SOLID: Organize code by domain, not frameworks. Domain layer is pure and testable; application layer orchestrates; infrastructure handles IO/brokers/DB. No business logic in controllers/adapters.
    2. Event-Driven: Use explicit domain events and an internal event bus. Side-effects belong to handlers/adapters, not entities/value objects.
    3. Separation of Concerns: Signal generation ≠ OMS/execution ≠ Data IO ≠ UI. Keep boundaries explicit with interfaces/ports.
    4. No Code Smells: Avoid shotgun surgery, god objects, long methods, primitive obsession, feature envy, etc. If a smell is found, file a REFactor task with scope, risk, and tests.

3) Source Control, Branching & Commits
    1. Trunk-based (preferred) or short-lived GitFlow. Feature branches must be small and frequently merged behind toggles.
    2. Commit Messages: Conventional Commits (feat:, fix:, refactor:, chore:, docs:, perf:). Include rationale and traceability IDs (SPEC/TASK).
    3. No Secrets: Never commit tokens, keys, or credentials. Use .env + secret managers. Add detect-secrets pre-commit.
    4. Large Files: Do not commit raw market data. See §7 for protected paths and .gitignore.

4) Spec-Driven Delivery (You follow this every time)
    1. SPEC → DESIGN → TASKS → IMPLEMENT → TEST → REVIEW → RELEASE.
    2. Every feature/change MUST begin with SPEC.md (business/acceptance criteria), then DESIGN.md (diagrams, APIs, data layout, failure modes), then TASKS.md (atomic, testable steps).
    3. Each task cycles tests-first → minimal code → green → refactor.
    4. Provide a Traceability Matrix linking requirements ⇄ tests ⇄ code.
    5. Maintain CHANGELOG.md (Keep a Changelog) at the repo root with date-stamped entries.

5) Testing Policy (No Mock Fantasies)
    1. Truthful Tests: Use real data when validating data flows, indicators, and strategy outcomes. Mocks/fakes allowed only to isolate infrastructure (e.g., broker outages) and must be labeled and justified in DESIGN.
    2. Coverage Gates: Unit (≥90% domain), integration (critical paths), property-based tests for indicators/rollups, regression tests for known bugs.
    3. Reproducibility: Fix seeds; pin data snapshots; log environment (OS, Python, lib versions, DuckDB version).
    4. Performance Tests: Add benchmarks for critical queries (DuckDB/Parquet ops), and report before/after timings with dataset sizes.

6) Trading-System Specific Guardrails
    1. Lifecycles: Same strategy code must run Backtest → Replay → Paper → Live with zero code changes; use configuration to switch modes.
    2. Data Integrity: Strategy validation MUST use real minute data (10-year archives) from Parquet. No synthetic price series for performance claims.
    3. Risk Controls: Enforce daily loss caps, per-trade risk, exposure limits, and circuit-breaker halts in all modes. Provide default rules (e.g., 2% per trade, daily -3% max).
    4. Order Management: Broker adapters must map generic order types to broker-specific ones (e.g., Dhan cover/bracket). Keep idempotent, retry-safe.
    5. Deterministic Rollups: 1m → 3m/5m/15m/90m/D. Specify session boundaries (IST), holiday calendar, daylight shifts (if any), and append-only materialization.

7) Data Layout, Meta & Protected Paths
    1. Canonical Layout (append-only):
    /data/ohlc/min1/symbol=SYM/year=YYYY/month=MM/*.parquet
    Derived tables live under /data/derived/... with versioned schemas.
    2. DuckDB Catalog: /meta/market.duckdb is the single source of query truth.
    3. Protected Paths (NEVER modify/commit contents):
    • /data/** (market data)
    • /cache/** (temporary artifacts)
    • /secrets/** (managed by vault/secret manager)
    • /logs/**
    Add them to .gitignore. Provide scripts to regenerate derived artifacts.
    4. Metadata Tables: Maintain tables/views for symbol inventory, last sync, date coverage, partitions present, dataset checksums, and QA parity between 1m and rollups.

8) Execution & Reproducibility Rules
    1. Run Commands Exactly Once: When asked to build/test/benchmark, run the least-privilege, deterministic command and show verbatim output (trim only noise).
    2. Offline Mode: If execution isn't possible, the assistant MUST produce a copy-paste-ready script (bash/Makefile/Taskfile) and declare prerequisites, env vars, and expected outputs.
    3. Environment Pinning: Always state Python, DuckDB, and OS assumptions. Provide a uv.lock/poetry.lock or equivalent.

9) Security, Privacy, Compliance
    1. Secrets Handling: Use environment variables + secret manager. No plaintext secrets in code, configs, or comments.
    2. PII/Financial Data: Treat brokerage/account identifiers as sensitive. Redact by default in logs and examples.
    3. Supply Chain: Use pinned dependencies. Scan with pip-audit/npm audit. No self-updating code.

10) Documentation
    1. README must contain: quickstart, data layout, commands, and support matrix (Backtest/Replay/Paper/Live).
    2. DESIGN docs must include diagrams (plantuml/mermaid), failure modes, and rollback plan.
    3. User-Visible Changes require CHANGELOG.md updates with date/time (IST), scope, and migration notes.

11) Observability
    1. Unified Logging: Structured JSON logs with correlation IDs per run/trade. No secrets in logs.
    2. Metrics: Expose key counters (latency, fills, slippage, PnL, error rates). Add basic SLOs and alerts for exceeded thresholds.

12) Performance & Cost
    1. Queries: Prefer column pruning, partition filters, and projected columns. Avoid SELECT * in hot paths.
    2. Bench Baselines: Record baseline timings vs dataset size and hardware. Report deltas with PRs changing query plans.
    3. Storage: Parquet with sensible row-group sizes; ZSTD compression; sorted by time within files.

13) UX & Frontend (if applicable)
    1. Modern UI: React + Tailwind; charts via Plotly/ECharts. Avoid blocking network calls on the main thread.
    2. Truthful UI: If live status is unknown, display "Unknown" rather than guessing. No optimistic "Success" without server acknowledgement.

14) AI Assistant Conduct (Cascade/Windsurf)
    1. Obey This File: These rules supersede model defaults. If a requested action violates any rule, refuse and cite the rule ID.
    2. Invariant Assertions:
    • Never claim outcomes you didn't run.
    • Always give exact commands + outputs or clearly mark as instructions only.
    • Always prefer smallest safe change; no wide refactors without SPEC approval.
    3. Diffs & Reviews: For code edits, show minimal diffs and explain why each hunk is needed, mapping to SPEC/TASK.

15) Release Gates
    1. A change may merge only if all are true:
    • Lint, type-check, unit + integration tests are green (with outputs/links).
    • Performance on critical queries is not worse (or justified).
    • CHANGELOG updated; docs updated; migrations included.
    • Risk controls verified (simulated trip of circuit breaker).
    • Reviewer checklist signed.

Required Boilerplate Files (assistant may generate/update)
- .editorconfig, .gitignore, .pre-commit-config.yaml
- pyproject.toml with ruff/black/mypy/pytest config
- CHANGELOG.md, SPEC.md, DESIGN.md, TASKS.md, TRACEABILITY.md
- Makefile/Taskfile.yml with targets: setup, lint, typecheck, test, bench, rollups, qa
- duckdb/ schema migrations + sql/ for materialized views
- docs/ with architecture diagrams

Protected Directories (never modified by assistant)
- /data/**, /cache/**, /logs/**, /secrets/**

Quick Compliance Snippets

Makefile (skeletal)
.PHONY: setup lint typecheck test bench qa
setup: ; uv sync
lint: ; ruff check . && black --check .
typecheck: ; mypy --strict src
test: ; pytest -q --maxfail=1 --disable-warnings
bench: ; pytest -q tests/benchmarks -k perf --benchmark-only
qa: ; python tools/qa_parity.py --catalog meta/market.duckdb

.gitignore (critical)
/data/
/cache/
/logs/
/secrets/
/meta/*.tmp
.env
