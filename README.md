# YouTube Video Intelligence MCP Server

An offline-testable **Model Context Protocol (MCP)** server in Python 3.11+ (`FastMCP` + `FastAPI` + SQLite 3 WAL) integrating with the **official YouTube Data API v3** so AI hosts (VS Code MCP, Claude Desktop) can discover similar content, analyze library engagement, and safely curate playlists behind explicit human confirmation.

---

## Problem & Solution Overview

- **Problem:** YouTube Data API v3 removed related-video search endpoints, enforces a strict **10,000-unit/day** project quota (`search.list` = 100 units), exposes untrusted video metadata susceptible to prompt injection, and leaves AI agents prone to mutating user accounts without approval.
- **Solution:**
  - **Deterministic Metadata Similarity (`FR-1`, `FR-2`):** Ranks videos and channels locally via Unicode NFC normalization, $2\times$ title / $1\times$ description smoothed TF-IDF cosine similarity ($w_1=0.65$), tag Jaccard ($w_2=0.25$), and category match ($w_3=0.10$), with automatic missing-tag re-weighting (`0.8667 / 0.1333`).
  - **Personalized Recommendations & Library Analytics (`FR-3`, `FR-4`):** Builds recency-weighted interest profiles excluding seen videos, and reports channel/category shares, monthly/quarterly trends, strict ISO-8601 duration buckets, and zero-division-safe period comparisons.
  - **Two-Phase Playlist Curation (`FR-5`):** Separates zero-write `propose_playlist` (0/1 knapsack duration packing + 15-minute SQLite `confirmation_token`) from `confirm_playlist` (`user_confirmed=True` + atomic `50 + 50N` quota pre-flight), neutralizing untrusted metadata with `MetadataSanitizer` (`untrusted_metadata=True`).
  - **Quota Guard & Provider Isolation (`SE-6`, `TQ-5`, `TQ-6`):** Isolates all API/OAuth calls behind `YouTubeProvider` (`LiveYouTubeProvider` vs. offline `FixtureMockProvider`), caches metadata in SQLite WAL mode (`24h` videos / `7d` channels), and blocks over-budget workflows before hitting the network.

---

## Architecture Summary

1. **Presentation & Protocol (`src/youtube_mcp/server.py`):** `FastMCP` (`stdio` & `/mcp` Streamable HTTP) + `FastAPI` (`GET /api/v1/health`, `GET /openapi.json`, `GET /docs`) with `stderr`-only logging (`ADR-001`).
2. **Security & Validation (`src/youtube_mcp/sanitizer.py`):** `InputValidator` and `MetadataSanitizer` (`ADR-005`).
3. **Domain Services (`src/youtube_mcp/services/`):** `SimilarityService`, `RecommendationService`, `AnalyticsService`, and `PlaylistService` (`SE-6`: zero external HTTP/API SDK imports).
4. **Quota & Persistence (`src/youtube_mcp/db.py`, `repository.py`, `quota_guard.py`):** SQLite 3 WAL mode (`quota_ledger`, `cached_videos`, `cached_channels`, `pending_playlists`) + `QuotaGuard` (`ADR-002`, `ADR-006`).
5. **External Provider Boundary (`src/youtube_mcp/providers/`):** Abstract `YouTubeProvider`, `LiveYouTubeProvider`, and `FixtureMockProvider` (`ADR-003`).

---

## Quickstart

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

# Run offline tests, linter, and Second Brain/skill/ADR validators
ruff check .
pytest -v
python scripts/run_local_check.py

# Start MCP stdio server (for VS Code / Claude Desktop)
python -m youtube_mcp.server

# Or start FastAPI + Streamable HTTP server on loopback
uvicorn youtube_mcp.server:app --host 127.0.0.1 --port 8000
```

---

## Documentation & Engineering Artifacts

- **End-User & Client Setup Guide:** [docs/user-guide.md](docs/user-guide.md)
- **Developer API & MCP Tool Reference:** [docs/api-reference.md](docs/api-reference.md)
- **OpenAPI 3.1 Schema:** [docs/openapi.json](docs/openapi.json)
- **System Architecture & Diagrams (`SE-2`):** [docs/architecture.md](docs/architecture.md)
- **Architecture Decision Records (`SE-3`):** [docs/adr/README.md](docs/adr/README.md)
- **Requirements Traceability Matrix (`SE-5`):** [docs/traceability-matrix.md](docs/traceability-matrix.md)
- **Continuous Testing & Skill Evaluation Results (`TQ-7`):** [docs/test-results.md](docs/test-results.md)
- **Contributing & Git Workflow:** [CONTRIBUTING.md](CONTRIBUTING.md)
