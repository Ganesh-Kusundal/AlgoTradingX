Project Architecture & Code Smell Master Checklist (Spec‑Driven, DDD/Clean)

Use this single, living checklist to audit any trading/data project (backtest → replay → live). It encodes the guidelines we discussed: DDD + Ports & Adapters, SOLID, append‑only data, deterministic core, and zero “temporal naming” smells.

⸻

0) Readiness & Repo Hygiene
	•	SPEC.md present (problem, scope, constraints, acceptance criteria).
	•	DESIGN.md present (architecture diagram, dataflow, port interfaces, sequence diagrams).
	•	TASKS.md present (atomic, time‑boxed tasks with owners & due dates).
	•	CHANGELOG.md present (Keep a Changelog format; semantic versions).
	•	CONTRIBUTING.md (branching model, commit style, review rules).
	•	CODEOWNERS and PR template (with this checklist linked).
	•	pyproject.toml (ruff/black/mypy/pytest configs) or equivalent.
	•	Makefile/invoke/nox for one‑liners: make lint test type backtest.

⸻

1) Architecture – DDD + Ports & Adapters (Clean)
	•	Core is framework‑free: core/ contains only domain + application logic (no I/O, no DuckDB, no HTTP).
	•	Ports defined in core/ports/: MarketDataPort, BrokerPort, StoragePort, EventBusPort.
	•	Adapters live in adapters/ by concern: data/, broker/, backtesting/, messaging/, storage/.
	•	Composition roots in app/*/main.py wire ports → adapters via DI (no globals/singletons).
	•	Engine is deterministic: Same input snapshot ⇒ same outputs (seeded random if any).
	•	Bounded contexts identified (e.g., Market Data, OMS/Execution, Strategy, Reporting) with clear interfaces.
	•	Event‑driven core: domain events + event bus; side‑effects handled by subscribers/adapters.

⸻

2) Source Layout & Coupling
	•	No duplicate artifacts (e.g., two simulators). One place per responsibility.
	•	indicators/ extracted as pure, vectorized utilities (no I/O).
	•	strategies/ and scanners/ are plug‑ins (pure functions/classes) with a registry.
	•	interface/ hosts CLI/UI only; no business logic.
	•	config/ centralizes settings (pydantic/Hydra). No hard‑coded paths/keys.
	•	No cyclic imports between modules/packages (CI check for cycles).

⸻

3) Naming & Versioning (Smell‑free)
	•	No temporal names: avoid _FINAL, _V2, _NEW, _OPTIMIZED in filenames/classes.
	•	Semantic names reflect responsibility (e.g., TradingEngine, not Engine2).
	•	Version history lives in Git (tags/branches), not in filenames.
	•	No misc/, utils2/, or grab‑bag modules; relocate to clear ownership.

⸻

4) Strategy/Scanner Contracts
	•	Strategy interface: signal(candles, state, config) -> Signals typed.
	•	Scanner interface: scan(candles, config) -> RankedCandidates with score rationale.
	•	Registry: discover by name (--strategy ma_crossover --scanner volume_spike).
	•	Strategies/scanners are side‑effect‑free; state is explicit & serializable.

⸻

5) Data Layer (DuckDB/Parquet – Append‑Only, Fast)
	•	Append‑only Parquet archives; no in‑place mutation.
	•	Meta catalog table (DuckDB or Parquet) with: symbol, resolutions, min/max dates, row counts, last sync.
	•	Materialized heavy features when justified (e.g., ATR/VWAP) or efficient views.
	•	Columnar, vectorized queries; no Python row loops in hot paths.
	•	Time zones normalized; all timestamps carry tz info or an agreed convention.
	•	Reproducible snapshots: runs pin exact data ranges + versions.

⸻

6) Testing Pyramid
	•	Unit tests for indicators, position sizing, reducers, validators (fast, no I/O).
	•	Contract tests for ports (fake adapters that honor the interface).
	•	Integration tests: DuckDB read → strategy → orders → simulator → PnL.
	•	Acceptance/E2E: 09:50 selection → concentrate → pyramid → 15:15 close on a known day.
	•	Fixtures: small Parquet slices in tests/data/ (real, de‑identified if needed).
	•	Coverage threshold in CI (e.g., 85% unit lines/branches; 100% on ports).

⸻

7) Observability & Auditability
	•	Structured logging (JSON) with correlation IDs per run/trade.
	•	Execution log is append‑only (JSONL/Parquet) for replay/debug.
	•	Metrics exported (latency, orders/sec, slippage, reject rate, fill quality).
	•	Tracing hooks (optional) for critical paths.
	•	Deterministic seeds recorded in run metadata.

⸻

8) Reliability & Risk Controls
	•	Kill‑switches and daily risk caps configurable (max loss, max exposure, fail‑closed on adapter errors).
	•	Idempotent order handling; retries are safe.
	•	Backoff/jitter on broker/data retries; timeouts defined.
	•	Validation of inbound data (gaps, outliers) with quarantine.
	•	Clock sync checks (monotonic increments for candles/events).

⸻

9) Security & Secrets
	•	Secrets via env/secret manager; never in code/repo.
	•	Least privilege for broker/data creds; rotateable; auditable.
	•	No PII or sensitive logs; redaction in place.

⸻

10) Performance Checklist
	•	Hot loops proven vectorized; profiler traces committed.
	•	Batch size/chunking tuned (I/O vs memory trade‑off documented).
	•	Memory bounds measured; fails fast if limits exceeded.
	•	Cache policy defined (symbol meta, indicator windows); invalidation specified.

⸻

11) CI/CD Gates
	•	Lint (ruff/black), type (mypy), tests (pytest) all green.
	•	Import cycles check; public API surface enforced.
	•	SBOM/deps scan (pip‑audit/safety); pin versions.
	•	Smoke backtest on PR (small date range) must pass.
	•	Release tags auto‑build artifacts; CHANGELOG updated.

⸻

12) Documentation & UX
	•	Architecture diagram (C4 or similar) checked into docs/.
	•	Runbooks: backtest, replay, live playbooks with exact commands.
	•	Failure modes documented (broker down, late ticks, partial fills).
	•	Dashboards: minimal operational panels (latency, fills, PnL, risk caps).

⸻

13) Code Smells – Catalog & Quick Tests

Temporal Naming / Duplicate Artifact
	•	No files like *_FINAL.py, *_V2.py, *_new.py; history in Git.

God Class / Blob
	•	Classes < 300 lines; SRP respected; extract modules for indicators/IO.

Feature Envy / Inappropriate Intimacy
	•	Modules don’t peek into others’ internals; use ports.

Primitive Obsession
	•	Use value objects (Price, Symbol, Quantity) over raw floats/str.

Shotgun Surgery / Divergent Change
	•	Single responsibility; changes localized to one module.

Cyclic Dependencies
	•	Static analysis shows zero cycles.

Long Parameter Lists / Data Clumps
	•	Replace with config objects/VOs.

Magic Numbers
	•	Indicator/window constants named & centralized.

Dead Code / Commented‑out Blocks
	•	Removed; if needed, keep via Git history.

Global State / Singletons
	•	No mutable globals; DI used consistently.

Exception Swallowing
	•	No bare except; errors surfaced with context.

Inconsistent Error Handling
	•	Domain errors typed; adapters map exceptions coherently.

Non‑deterministic Tests
	•	Seeds fixed; flakiness tracked.

⸻

14) Trading Specific – Guardrails
	•	Position sizing deterministic; caps per symbol/day.
	•	ATR/VWAP/EMA calculations stable across chunk boundaries.
	•	Market hours & holidays respected; forced 15:15 close (configurable).
	•	Slippage and fees modeled; sensitivity tests run.

⸻

15) Go/No‑Go Criteria (per release)
	•	All CI gates ✅; coverage ≥ threshold.
	•	Acceptance suite on N recent days passes with expected KPIs.
	•	Risk caps exercised in chaos drill (simulated adapter failures).
	•	CHANGELOG + version tag pushed; artifacts archived with data snapshot ID.

⸻

Scoring (optional)

Score each section 0–2: (0 = missing, 1 = partial, 2 = solid). Target ≥ 85% overall before live.

Notes
	•	Keep this file close to PR template; reviewers must check boxes explicitly.
	•	Revisit quarterly; evolve standards as the codebase grows.