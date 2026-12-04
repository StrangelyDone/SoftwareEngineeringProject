# Requirements Traceability Matrix (`SE-5`)

**Project:** YouTube Video Intelligence MCP Server  
**Maintained In:** `docs/traceability-matrix.md`  
**Last Updated:** 2026-12-05  
**Source Baseline:** [docs/srs.pdf](srs.pdf) | [docs/architecture.md](architecture.md) | [docs/adr/README.md](adr/README.md) | [docs/development-plan.md](development-plan.md)

> **Status Legend:**  
> - `#1`–`#19` — Completed Stage 1 Issues & PRs (`#1`, `#3`, `#6`, `#7`, `#9`, `#11`, `#12`, `#15`, `#17`, `#19`).  
> - `#20`–`#37` — Completed Stage 2 Issues & PRs (ADRs, Architecture, Plan/Matrix, Server Skeleton, `local-check`, `TQ-7` evals, Stage 2 Review).  
> - `#38`–`#78` — Completed Stage 3 Issues & PRs across Milestones `M1` (`#38`–`#41` / `PR #52`–`#54`), `M2` (`#44`–`#49` / `PR #46`, `#48`, `#50`, `#51`), `M3` (`#55`–`#60`), `M4` (`#61`–`#68`), and `M5` (`#69`–`#74` / `PR #71`, `#72`, `#75`, `#76`, `#78`).  
> - `#79`–`#85` — Stage 4 Live Integration & `v1.0.0` Release (`SE-7` Docs `PR #80`, OAuth helper & telemetry fix `PR #82`, `DEF-005` `playlistNotFound` fix `PR #84`, Stage 4 Final Review Issue `#85` / `PR #86`).

---

## 1. Functional Requirements (`FR-1` to `FR-5`)

| Requirement ID | GitHub Issue | PR | Automated Test | Agent Skill | Second Brain Note |
|---|---|---|---|---|---|
| **`FR-1`** Similar Videos Ranking (`REQ-FR1-1`..`6`) | `#20`, `#22`, `#55`, `#61`, `#62`, `#63`, `#64`, `#70` | `PR #21`, `PR #23`, `PR #57`, `PR #66`, `PR #67`, `PR #68`, `PR #72` | `tests/test_similarity.py`, `tests/test_service_integration.py`, `tests/test_mcp_e2e.py`, `tests/test_video_to_playlist_workflow.py` | `video-to-playlist` (`SK-5`) | [[tf-idf-cosine-similarity-for-video-and-channel-ranking]], [[youtube-api-quota-system]], [[srs-requirements-index]] |
| **`FR-2`** Similar Channels Ranking (`REQ-FR2-1`..`4`) | `#20`, `#22`, `#55`, `#61`, `#62`, `#63`, `#64`, `#83` | `PR #21`, `PR #23`, `PR #57`, `PR #66`, `PR #67`, `PR #68`, `PR #84` | `tests/test_similarity.py`, `tests/test_service_integration.py`, `tests/test_mcp_e2e.py`, `tests/test_regressions.py` | N/A (MCP Tool) | [[tf-idf-cosine-similarity-for-video-and-channel-ranking]], [[youtube-api-quota-system]], [[srs-requirements-index]] |
| **`FR-3`** Personalized Recommendations | `#20`, `#22`, `#56`, `#61`, `#62`, `#63`, `#64`, `#83` | `PR #21`, `PR #23`, `PR #60`, `PR #66`, `PR #67`, `PR #68`, `PR #84` | `tests/test_analytics.py`, `tests/test_service_integration.py`, `tests/test_mcp_e2e.py`, `tests/test_regressions.py` | N/A (MCP Tool) | [[youtube-oauth2-flow]], [[youtube-engagement-library-analytics]], [[tf-idf-cosine-similarity-for-video-and-channel-ranking]] |
| **`FR-4`** Engagement & Library Analytics | `#20`, `#22`, `#56`, `#61`, `#62`, `#63`, `#64`, `#83` | `PR #21`, `PR #23`, `PR #60`, `PR #66`, `PR #67`, `PR #68`, `PR #84` | `tests/test_analytics.py`, `tests/test_service_integration.py`, `tests/test_mcp_e2e.py`, `tests/test_regressions.py` | N/A (MCP Tool) | [[youtube-engagement-library-analytics]], [[iso-8601-duration-parsing-and-playlist-constraint-packing]], [[youtube-oauth2-flow]] |
| **`FR-5`** Constraint-Based Playlist Creation & Two-Phase Gate (`REQ-FR5-1`..`7`) | `#20`, `#22`, `#56`, `#61`, `#62`, `#63`, `#64`, `#69`, `#70` | `PR #21`, `PR #23`, `PR #60`, `PR #66`, `PR #67`, `PR #68`, `PR #71`, `PR #72` | `tests/test_duration_knapsack.py`, `tests/test_service_integration.py`, `tests/test_mcp_e2e.py`, `tests/test_negative_security.py`, `tests/test_video_to_playlist_workflow.py` | `video-to-playlist` (`SK-5`) | [[iso-8601-duration-parsing-and-playlist-constraint-packing]], [[prompt-injection-defense-for-untrusted-youtube-metadata]], [[sqlite-wal-mode]] |

---

## 2. Database & Persistence Requirements (`REQ-DB-1` to `REQ-DB-4`)

| Requirement ID | GitHub Issue | PR | Automated Test | Agent Skill | Second Brain Note |
|---|---|---|---|---|---|
| **`REQ-DB-1`** SQLite 3 WAL Mode & Pragmas | `#20`, `#22`, `#26`, `#27`, `#38`, `#39`, `#41` | `PR #21`, `PR #23`, `PR #33`, `PR #34`, `PR #52`, `PR #54` | `tests/test_smoke.py`, `tests/test_db_wal.py`, `tests/test_repository.py` | `local-check` (`SK-4`) | [[sqlite-wal-mode]], [[srs-requirements-index]] |
| **`REQ-DB-2`** `quota_ledger` Table & Atomic Accounting | `#20`, `#22`, `#38`, `#39`, `#40`, `#41` | `PR #21`, `PR #23`, `PR #52`, `PR #53`, `PR #54` | `tests/test_repository.py`, `tests/test_quota_guard.py` | `local-check` (`SK-4`) | [[sqlite-wal-mode]], [[youtube-api-quota-system]] |
| **`REQ-DB-3`** `cached_videos` (24h) & `cached_channels` (7d) Tables | `#20`, `#22`, `#38`, `#39`, `#41` | `PR #21`, `PR #23`, `PR #52`, `PR #54` | `tests/test_repository.py` | N/A | [[sqlite-wal-mode]], [[youtube-api-quota-system]] |
| **`REQ-DB-4`** `pending_playlists` Table & 15-min Token Lifecycle | `#20`, `#22`, `#38`, `#39`, `#41`, `#56`, `#69` | `PR #21`, `PR #23`, `PR #52`, `PR #54`, `PR #60`, `PR #71` | `tests/test_repository.py`, `tests/test_duration_knapsack.py`, `tests/test_negative_security.py` | `video-to-playlist` (`SK-5`) | [[sqlite-wal-mode]], [[prompt-injection-defense-for-untrusted-youtube-metadata]] |

---

## 3. Testing & Quality Requirements (`TQ-1` to `TQ-8`)

| Requirement ID | GitHub Issue | PR | Automated Test | Agent Skill | Second Brain Note |
|---|---|---|---|---|---|
| **`TQ-1`** Unit Tests (Similarity, Duration, Knapsack, Quota Math) | `#20`, `#27`, `#38`, `#39`, `#40`, `#41`, `#55`, `#56` | `PR #21`, `PR #34`, `PR #52`, `PR #53`, `PR #54`, `PR #57`, `PR #60` | `tests/test_db_wal.py`, `tests/test_repository.py`, `tests/test_quota_guard.py`, `tests/test_sanitizer.py`, `tests/test_similarity.py`, `tests/test_analytics.py`, `tests/test_duration_knapsack.py` | `local-check` (`SK-4`) | [[tf-idf-cosine-similarity-for-video-and-channel-ranking]], [[iso-8601-duration-parsing-and-playlist-constraint-packing]] |
| **`TQ-2`** Integration Tests (Provider + Services + SQLite) | `#20`, `#26`, `#27`, `#44`, `#45`, `#46`, `#49`, `#61`, `#62`, `#63`, `#64` | `PR #21`, `PR #33`, `PR #34`, `PR #46`, `PR #48`, `PR #50`, `PR #51`, `PR #66`, `PR #67`, `PR #68`, `PR #82` | `tests/test_smoke.py`, `tests/test_health.py`, `tests/test_provider_contract.py`, `tests/test_service_integration.py`, `tests/test_server_tools.py`, `tests/test_error_mapping.py` | `local-check` (`SK-4`) | [[provider-pattern-isolation]], [[sqlite-wal-mode]] |
| **`TQ-3`** End-to-End MCP Protocol Tests (`FR-1`..`FR-5`) | `#22`, `#61`, `#62`, `#63`, `#64`, `#70` | `PR #23`, `PR #66`, `PR #67`, `PR #68`, `PR #72` | `tests/test_mcp_e2e.py`, `tests/test_video_to_playlist_workflow.py` | `local-check` (`SK-4`), `video-to-playlist` (`SK-5`) | [[mcp-architecture]], [[fastmcp-python-sdk]] |
| **`TQ-4`** Negative & Security Tests (Edge Cases, OAuth 7d Expiry, Prompt Injection) | `#20`, `#22`, `#44`, `#45`, `#46`, `#49`, `#55`, `#69`, `#83` | `PR #21`, `PR #23`, `PR #46`, `PR #48`, `PR #50`, `PR #51`, `PR #57`, `PR #71`, `PR #82`, `PR #84` | `tests/test_provider_models_and_exceptions.py`, `tests/test_fixture_mock_provider.py`, `tests/test_live_provider.py`, `tests/test_provider_contract.py`, `tests/test_sanitizer.py`, `tests/test_negative_security.py`, `tests/test_regressions.py` | `video-to-playlist` (`SK-5`) | [[youtube-oauth2-flow]], [[prompt-injection-defense-for-untrusted-youtube-metadata]], [[provider-pattern-isolation]] |
| **`TQ-5`** Offline Fixture-Based CI (Zero Live YouTube Calls on PRs) | `#20`, `#26`, `#27`, `#38`, `#41`, `#44`, `#45`, `#46`, `#49`, `#61`, `#62`, `#63`, `#64`, `#73` | `PR #3`, `PR #21`, `PR #33`, `PR #34`, `PR #46`, `PR #48`, `PR #50`, `PR #51`, `PR #54`, `PR #66`, `PR #67`, `PR #68`, `PR #75` | `.github/workflows/ci.yml`, `.github/workflows/live-smoke.yml`, `tests/test_smoke.py`, `tests/test_db_wal.py`, `tests/test_health.py`, `tests/test_repository.py`, `tests/test_quota_guard.py`, `tests/test_provider_models_and_exceptions.py`, `tests/test_fixture_mock_provider.py`, `tests/test_live_provider.py`, `tests/test_live_smoke.py`, `tests/test_provider_contract.py`, `tests/test_service_integration.py`, `tests/test_mcp_e2e.py`, `tests/fixtures/*.json` | `local-check` (`SK-4`) | [[provider-pattern-isolation]], [[youtube-api-quota-system]] |
| **`TQ-6`** Pre-Flight Quota Guard (Reject Before API Call) | `#20`, `#22`, `#38`, `#40`, `#41` | `PR #21`, `PR #23`, `PR #53`, `PR #54` | `tests/test_quota_guard.py` | `local-check` (`SK-4`) | [[youtube-api-quota-system]], [[sqlite-wal-mode]] |
| **`TQ-7`** Pre-Submission Agent Skill Evaluations | `#29`, `#70`, `#74` | `PR #36`, `PR #72`, `PR #76`, `PR #78` | `scripts/validate_skills.py`, `tests/test_video_to_playlist_workflow.py`, `docs/test-results.md` | `brain-ingest`, `brain-refine`, `brain-query`, `local-check`, `video-to-playlist` | [[srs-requirements-index]] |
| **`TQ-8`** Regression Tests for Every Fixed Defect | `#8`, `#28`, `#58`, `#73`, `#83` | `PR #9`, `PR #35`, `PR #59`, `PR #75`, `PR #84` | `docs/defect-log.md`, `tests/test_regressions.py` | `local-check` (`SK-4`) | [[srs-requirements-index]] |

---

## 4. Software Engineering & Architecture Requirements (`SE-1` to `SE-7`)

| Requirement ID | GitHub Issue | PR | Automated Test | Agent Skill | Second Brain Note |
|---|---|---|---|---|---|
| **`SE-1`** Software Requirements Specification (`docs/srs.pdf`) | `#18` | `PR #19` | CI Doc & Brain Checks | `brain-query` (`SK-3`) | [[srs-requirements-index]] |
| **`SE-2`** System Architecture, UML & ER Diagrams (`docs/architecture.md`) | `#22` | `PR #23` | Mermaid Syntax Render Check | `brain-query` (`SK-3`) | [[mcp-architecture]], [[sqlite-wal-mode]], [[provider-pattern-isolation]] |
| **`SE-3`** Architecture Decision Records (`docs/adr/001..006`) | `#20` | `PR #21` | `scripts/validate_adrs.py` | `brain-query` (`SK-3`) | [[fastmcp-python-sdk]], [[sqlite-wal-mode]], [[provider-pattern-isolation]], [[youtube-api-quota-system]] |
| **`SE-4`** Development Plan & Task Breakdown (`docs/development-plan.md`) | `#31`, `#42`, `#74`, `#85` | `PR #32`, `PR #43`, `PR #65`, `PR #76` | Peer Review Checklist | `brain-query` (`SK-3`) | [[srs-requirements-index]] |
| **`SE-5`** Live Traceability Matrix (`docs/traceability-matrix.md`) | `#31`, `#41`, `#61`, `#62`, `#63`, `#64`, `#73`, `#74`, `#79`, `#85` | `PR #32`, `PR #54`, `PR #66`, `PR #67`, `PR #68`, `PR #75`, `PR #76`, `PR #78`, `PR #80`, `PR #86` | `tests/test_service_integration.py`, `tests/test_mcp_e2e.py`, Peer Review & Link Check | `brain-query` (`SK-3`) | [[srs-requirements-index]] |
| **`SE-6`** Abstract `YouTubeProvider` Boundary (`src/youtube_mcp/providers/`) | `#20`, `#22`, `#26`, `#44`, `#45`, `#46`, `#49` | `PR #21`, `PR #23`, `PR #33`, `PR #46`, `PR #48`, `PR #50`, `PR #51` | `tests/test_smoke.py`, `tests/test_provider_models_and_exceptions.py`, `tests/test_fixture_mock_provider.py`, `tests/test_live_provider.py`, `tests/test_provider_contract.py` | `local-check` (`SK-4`) | [[provider-pattern-isolation]] |
| **`SE-7`** HTTP Health (`GET /api/v1/health`), OpenAPI (`/openapi.json`) & User/API Documentation | `#20`, `#22`, `#26`, `#27`, `#79`, `#85` | `PR #21`, `PR #23`, `PR #33`, `PR #34`, `PR #80`, `PR #82` | `tests/test_smoke.py`, `tests/test_health.py`, `README.md`, `docs/user-guide.md`, `docs/api-reference.md`, `docs/openapi.json`, `scripts/oauth_login.py` | `local-check` (`SK-4`) | [[fastmcp-python-sdk]], [[mcp-architecture]] |

---

## 5. Second Brain & SDLC Governance (`SB-1` to `SB-6`)

| Requirement ID | GitHub Issue | PR | Automated Test | Agent Skill | Second Brain Note |
|---|---|---|---|---|---|
| **`SB-1`** PARA Vault Structure, YAML Frontmatter & `[[wikilinks]]` | `#4`, `#85` | `PR #7` | `scripts/check_brain.py` / `scripts/validate_brain.py` (CI) | `brain-ingest` (`SK-1`), `brain-refine` (`SK-2`) | [[srs-requirements-index]] |
| **`SB-2`** Stage Review Notes & Reflections | `#4`, `#30`, `#74`, `#85` | `PR #7`, `PR #37`, `PR #76`, `PR #86` | `scripts/check_brain.py` / `scripts/validate_brain.py` (CI) | `brain-refine` (`SK-2`) | [[stage-1-review]], [[stage-2-review]], [[stage-3-review]], [[stage-4-review]] |
| **`SB-3`** Explicit `brain/` Citations in Every ADR & Skill | `#16`, `#20`, `#70` | `PR #17`, `PR #21`, `PR #72` | `scripts/validate_skills.py`, `scripts/validate_adrs.py`, `tests/test_video_to_playlist_workflow.py` | `brain-query` (`SK-3`), `brain-refine` (`SK-2`) | [[mcp-architecture]], [[fastmcp-python-sdk]], [[sqlite-wal-mode]], [[provider-pattern-isolation]] |
| **`SB-4`** Root AI Contract (`AGENTS.md`) | `#5`, `#18` | `PR #6`, `PR #19` | CI Lint & Secret Scan | All Skills (`SK-1`–`SK-5`) | [[srs-requirements-index]] |
| **`SB-5`** PR-Gated Changes to Code, Skills, Docs & `brain/` | `#2` | `PR #3` | GitHub Branch Protection + `.github/workflows/ci.yml` | All Skills (`SK-1`–`SK-5`) | [[srs-requirements-index]] |
| **`SB-6`** Visible Individual Attribution in Git & `brain/` | `#1`–`#85` (All Tracked Issues) | `PR #1`–`#84` (All Merged PRs) | Git Commit History (`git shortlog -sn`) & `brain/log.md` Audit | `brain-ingest` (`SK-1`), `brain-refine` (`SK-2`) | [[srs-requirements-index]] |

---

## 6. Agent Skills (`SK-1` to `SK-5`)

| Requirement ID | GitHub Issue | PR | Automated Test | Agent Skill | Second Brain Note |
|---|---|---|---|---|---|
| **`SK-1`** Ingest Research into `brain/inbox/` + `brain/log.md` | `#10`, `#14` | `PR #11`, `PR #12`, `PR #15` | `scripts/validate_skills.py`, `docs/test-results.md` | `.agents/skills/brain-ingest/SKILL.md` | [[srs-requirements-index]] |
| **`SK-2`** Refine PARA Folders, Deduplicate & Fix Links | `#16` | `PR #17` | `scripts/validate_skills.py`, `scripts/check_brain.py`, `docs/test-results.md` | `.agents/skills/brain-refine/SKILL.md` | [[srs-requirements-index]] |
| **`SK-3`** Grounded Vault Querying & ADR/Doc Drafting | `#16` | `PR #17` | `scripts/validate_skills.py`, `docs/test-results.md` | `.agents/skills/brain-query/SKILL.md` | [[mcp-architecture]], [[srs-requirements-index]] |
| **`SK-4`** Local Build, Test, Boot & Read-Only Health Check | `#28` | `PR #35` | `scripts/validate_skills.py`, `scripts/run_local_check.py`, `tests/test_run_local_check.py`, `tests/test_health.py` | `.agents/skills/local-check/SKILL.md` | [[fastmcp-python-sdk]], [[sqlite-wal-mode]] |
| **`SK-5`** End-to-End Video-to-Playlist Curation Workflow | `#70` | `PR #72` | `scripts/validate_skills.py`, `tests/test_mcp_e2e.py`, `tests/test_video_to_playlist_workflow.py` | `.agents/skills/video-to-playlist/SKILL.md` | [[iso-8601-duration-parsing-and-playlist-constraint-packing]], [[prompt-injection-defense-for-untrusted-youtube-metadata]], [[tf-idf-cosine-similarity-for-video-and-channel-ranking]], [[agent-skills-format-specification]] |

---

## 7. Non-Functional Requirements, Constraints & Closed TBDs

| Requirement ID | GitHub Issue | PR | Automated Test | Agent Skill | Second Brain Note |
|---|---|---|---|---|---|
| **`NFR-PERF-1`** Offline Test Suite `<15s` | `#20`, `#38`, `#41`, `#45`, `#49`, `#74`, `#83` | `PR #21`, `PR #51`, `PR #54`, `PR #48`, `PR #76`, `PR #84` | `tests/test_repository.py`, `tests/test_quota_guard.py`, `tests/test_fixture_mock_provider.py`, `tests/test_provider_contract.py`, `pytest` CI Runtime Check (`2.85s`) | `local-check` (`SK-4`) | [[provider-pattern-isolation]] |
| **`NFR-PERF-2`** Similarity Ranking `<500 ms` (200 Cached Videos) | `#20`, `#55` | `PR #21`, `PR #57` | `tests/test_similarity.py` (benchmark) | N/A | [[tf-idf-cosine-similarity-for-video-and-channel-ranking]] |
| **`NFR-PERF-3`** Zero-Quota Cached Metadata Reuse | `#20`, `#38`, `#39`, `#41` | `PR #21`, `PR #52`, `PR #54` | `tests/test_repository.py` | N/A | [[sqlite-wal-mode]], [[youtube-api-quota-system]] |
| **`NFR-QUAL-1`..`4`** Provider Isolation, Backoff, Lint, JSON Schema 2020-12 | `#20`, `#22`, `#44`, `#46`, `#49`, `#61`, `#62`, `#63`, `#64` | `PR #21`, `PR #23`, `PR #46`, `PR #50`, `PR #51`, `PR #66`, `PR #67`, `PR #68`, `PR #82` | `ruff check .`, `tests/test_provider_models_and_exceptions.py`, `tests/test_live_provider.py`, `tests/test_provider_contract.py`, `tests/test_service_integration.py`, `tests/test_mcp_e2e.py` | `local-check` (`SK-4`) | [[provider-pattern-isolation]], [[fastmcp-python-sdk]] |
| **`NFR-SAFE-1`..`3`** Quota Ceiling, Non-Destructive Writes, SQLite ACID | `#20`, `#22`, `#38`, `#39`, `#40`, `#41`, `#56`, `#69` | `PR #21`, `PR #23`, `PR #52`, `PR #53`, `PR #54`, `PR #60`, `PR #71` | `tests/test_repository.py`, `tests/test_quota_guard.py`, `tests/test_duration_knapsack.py`, `tests/test_negative_security.py` | `video-to-playlist` (`SK-5`) | [[youtube-api-quota-system]], [[sqlite-wal-mode]] |
| **`NFR-SEC-1`..`4`** Zero Secrets, Prompt Injection Defense, Input Validation, Zero PII Fixtures | `#20`, `#22`, `#45`, `#46`, `#49`, `#55`, `#69` | `PR #21`, `PR #23`, `PR #48`, `PR #50`, `PR #51`, `PR #57`, `PR #71`, `PR #82` | CI Secret Scanning, `scripts/oauth_login.py`, `tests/test_fixture_mock_provider.py`, `tests/test_live_provider.py`, `tests/test_provider_contract.py`, `tests/test_sanitizer.py`, `tests/fixtures/*.json`, `tests/test_negative_security.py` | `video-to-playlist` (`SK-5`) | [[prompt-injection-defense-for-untrusted-youtube-metadata]], [[youtube-oauth2-flow]] |
| **`CON-1`..`3`** Official API v3 Only, No Scraping, 10,000 Units/Day Budget | `#20`, `#38`, `#40`, `#41`, `#46`, `#49` | `PR #21`, `PR #50`, `PR #51`, `PR #53`, `PR #54` | `tests/test_live_provider.py`, `tests/test_provider_contract.py`, `tests/test_quota_guard.py`, Code Review | `local-check` (`SK-4`) | [[youtube-api-quota-system]], [[provider-pattern-isolation]] |
| **`TBD-01`** Discovery Soft Warning (`300` units) & `max_search_pages=2` (**Closed by ADR-006**) | `#20`, `#38`, `#40`, `#41` | `PR #21`, `PR #53`, `PR #54` | `tests/test_quota_guard.py` | `brain-query` (`SK-3`) | [[youtube-api-quota-system]] |
| **`TBD-02`** Similarity Weights `0.65 / 0.25 / 0.10` + Missing-Tag Fallback (**Closed by ADR-004**) | `#20`, `#55` | `PR #21`, `PR #57` | `tests/test_similarity.py` | `brain-query` (`SK-3`) | [[tf-idf-cosine-similarity-for-video-and-channel-ranking]] |
| **`TBD-03`** Cache TTLs: `cached_videos=24h`, `cached_channels=7d` (**Closed by ADR-002**) | `#20`, `#38`, `#39`, `#41` | `PR #21`, `PR #52`, `PR #54` | `tests/test_repository.py` | `brain-query` (`SK-3`) | [[sqlite-wal-mode]] |
