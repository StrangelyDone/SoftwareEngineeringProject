## [0.3.0-stage3] - 2026-12-03

### Added
- **SQLite WAL Repository & Quota Guard (`M1`, `REQ-DB-1`–`4`, `TQ-6`):** Implemented `SQLiteRepository` CRUD, 24h/7d metadata cache TTLs (`TBD-03`), 15-minute `pending_playlists` state transitions, atomic 10,000-unit daily `QuotaGuard`, 300-unit soft warnings (`TBD-01`), and `max_search_pages=2`.
- **`YouTubeProvider` Boundary & Offline Fixtures (`M2`, `SE-6`, `TQ-4`, `TQ-5`):** Added Pydantic domain models, 6 safe `YouTubeMCPError` subclasses, zero-PII fixture corpus (`tests/fixtures/`), `FixtureMockProvider` with fault injection, `LiveYouTubeProvider` (OAuth 2.0 refresh + bounded 429/5xx backoff), and mock/live contract tests.
- **Core Domain Engines (`M3`, `FR-1`–`FR-5`, `TBD-02`, `NFR-PERF-2`):** Implemented `InputValidator`, `MetadataSanitizer` (`untrusted_metadata=True`), `SimilarityService` (`0.65 / 0.25 / 0.10` weights + missing-tag `0.8667 / 0.1333` fallback + `<500 ms` 200-video benchmark), `RecommendationService`, `AnalyticsService`, and `PlaylistService` (strict ISO-8601 parsing, 0/1 knapsack packing, two-phase `propose_playlist` / `confirm_playlist` gate).
- **FastMCP Tool Surface & E2E Tests (`M4`, `NFR-QUAL-4`, `TQ-2`, `TQ-3`):** Registered all 6 MCP tools (`FR-1`–`FR-5`) in `src/youtube_mcp/server.py` with Draft 2020-12 JSON Schemas, safe `CallToolResult(isError=True)` error mapping, service integration tests, and FastMCP E2E protocol tests.
- **Security Hardening, `video-to-playlist` Skill & Live Smoke (`M5`, `SK-5`, `TQ-4`, `TQ-5`, `TQ-7`, `TQ-8`):** Added 35 negative/security tests, shipped `.agents/skills/video-to-playlist/SKILL.md`, added the capped 50-unit weekly `.github/workflows/live-smoke.yml` (`live_api` marker isolated from PR CI), established `docs/defect-log.md` + `tests/test_regressions.py` (`DEF-001`–`DEF-004`), recorded full Stage 3 `TQ-7` evaluations in `docs/test-results.md`, backfilled `docs/traceability-matrix.md`, and added `brain/projects/stage-3-review.md`.

## [0.2.0-stage2] - 2026-11-27

### Added
- **Agent Skills (`SK-2`, `SK-3`, `SK-4`):** Implemented `.agents/skills/brain-refine/SKILL.md`, `.agents/skills/brain-query/SKILL.md`, and `.agents/skills/local-check/SKILL.md` with local verification runner.
- **Architecture Decision Records (`SE-3`, `SB-3`):** Added `docs/adr/001` through `docs/adr/006` locking runtime (`FastMCP` + `FastAPI`), SQLite WAL storage + 24h/7d cache TTLs (closing `TBD-03`), `YouTubeProvider` isolation (`SE-6`), TF-IDF similarity weights `0.65 / 0.25 / 0.10` (closing `TBD-02`), two-phase playlist confirmation + prompt-injection defense (`FR-5`), and pre-flight quota guard + 300-unit soft warning (closing `TBD-01`).
- **System Architecture & Planning (`SE-2`, `SE-4`, `SE-5`):** Added `docs/architecture.md` (layered component, SQLite ER, UML class, and 3 sequence diagrams + 6 MCP tool contracts + exception hierarchy), `docs/development-plan.md`, and live `docs/traceability-matrix.md`.
- **Runnable Server Skeleton (`SE-6`, `SE-7`, `REQ-DB-1`):** Scaffolded `src/youtube_mcp/` (`config.py`, `db.py` in WAL mode with 4 tables, abstract `YouTubeProvider`, `FixtureMockProvider` stub, and `FastAPI`/`FastMCP` server with `GET /api/v1/health` and `/openapi.json`).
- **Offline Verification & Skill Evals (`TQ-5`, `TQ-7`):** Added offline `tests/test_db_wal.py` and `tests/test_health.py`, pinned dependencies in `pyproject.toml`, and documented all 4 active skill evaluation runs in `docs/test-results.md`.
- **Governance & Retrospective (`SB-2`):** Added Stage 2 AI session log and `brain/projects/stage-2-review.md`.

### Changed
- Graduated Stage 1 research notes from `brain/inbox/` into `brain/resources/` via `brain-refine` and synchronized `brain/index.md` and `brain/log.md`.
