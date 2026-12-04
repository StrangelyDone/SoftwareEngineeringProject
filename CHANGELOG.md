## [1.0.0] - 2026-12-05

### Added
- **User & Developer Documentation (`SE-7`, `#79`, `PR #80`):** Added root `README.md`, `docs/user-guide.md`, `docs/api-reference.md`, exported static `docs/openapi.json` (`OpenAPI 3.1.0`), and registered the `youtube-mcp` console entrypoint in `pyproject.toml`.
- **Local OAuth 2.0 Login Helper (`PR #82`):** Added `scripts/oauth_login.py` using Python stdlib + `httpx` with ephemeral `127.0.0.1` loopback callback, `state` verification, `access_type=offline&prompt=consent`, `0o600` atomic token storage, and zero secret console output; updated `docs/user-guide.md` with `oauth_login.py` and `~/.copilot/mcp-config.json` setup.
- **Stage 4 Governance & Traceability (`SB-1`, `SB-2`, `SE-4`, `SE-5`, `#85`):** Completed `brain-refine` vault audit, added `brain/projects/stage-4-review.md`, synchronized `brain/index.md` and `brain/log.md`, and reconciled `docs/traceability-matrix.md`, `docs/development-plan.md`, and `docs/defect-log.md` through `PR #84` / Issue `#85`.

### Fixed
- **FastAPI + OpenTelemetry 1.46 Compatibility (`PR #82`):** Guarded `FastAPI.__init__` in `src/youtube_mcp/server.py` to disable unused native telemetry and capped `opentelemetry-api<1.46.0` in `pyproject.toml`, resolving CI `TypeError` failures in `TestClient` routes.
- **Resilient Live Playlist & Upload Fetching (`DEF-005`, `#83`, `PR #84`):** Added `safe_get_playlist_items()` in `src/youtube_mcp/services/_cache.py` to skip `HTTP 404 playlistNotFound` playlists/uploads with a `WARNING` log across `AnalyticsService` (`FR-4`), `RecommendationService` (`FR-3`), and `SimilarityService._load_channel_uploads` (`FR-2`), backed by `TQ-8` regression coverage in `tests/test_regressions.py`.

### Verified System Summary (`v1.0.0`)
- **Functional Tools (`FR-1`–`FR-5`):** `find_similar_videos`, `find_similar_channels`, `get_recommendations`, `analyze_user_engagement`, `propose_playlist`, and two-phase gated `confirm_playlist`.
- **Quality & Safety (`TQ-1`–`TQ-8`, `SE-1`–`SE-7`):** 239 offline tests passing (`< 15s`), SQLite WAL mode with atomic 10,000-unit daily `QuotaGuard`, zero-PII fixtures, `DEF-001`–`DEF-005` regression coverage, and `SK-1`–`SK-5` validated Agent Skills.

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
