# Developer API & MCP Tool Reference (`SE-7`)

**Service:** `youtube-video-intelligence-mcp` (`src/youtube_mcp/server.py`)  
**OpenAPI 3.1 Specification:** [docs/openapi.json](openapi.json)  
**Governing Architecture & ADRs:** [docs/architecture.md](architecture.md) | [ADR-001](adr/001-python-fastmcp-and-fastapi-runtime.md) | [ADR-004](adr/004-similarity-scoring-and-weights.md) | [ADR-005](adr/005-two-phase-playlist-confirmation-and-prompt-injection.md) | [ADR-006](adr/006-preflight-quota-guard-and-warning-threshold.md)

---

## 1. Transports & Entrypoints

| Transport / Interface | Entrypoint / URL | Purpose |
|---|---|---|
| **MCP `stdio`** | `youtube-mcp` or `python -m youtube_mcp.server` | Primary local transport for VS Code MCP and Claude Desktop. Logs exclusively to `stderr` so `stdout` carries only JSON-RPC 2.0 frames. |
| **MCP Streamable HTTP** | `http://127.0.0.1:8000/mcp` (mounted FastMCP ASGI app) | HTTP/SSE MCP transport served alongside FastAPI (`uvicorn youtube_mcp.server:app`). |
| **HTTP Health & OpenAPI** | `GET /api/v1/health`, `GET /openapi.json`, `GET /docs` | Read-only loopback verification endpoints (`SE-7`, `SK-4`); consume zero YouTube API quota. |

### Provider Mode Selection
When none of `YOUTUBE_API_KEY`, `YOUTUBE_OAUTH_CLIENT_ID`, `YOUTUBE_OAUTH_CLIENT_SECRET`, or `YOUTUBE_OAUTH_TOKEN_PATH` are configured, the server boots with `FixtureMockProvider` over `tests/fixtures/` for safe offline verification. When any credential is configured, `LiveYouTubeProvider` handles official YouTube Data API v3 calls (`CON-1`).

---

## 2. MCP Resources

No `@server.resource(...)` endpoints are currently registered in `src/youtube_mcp/server.py`. All discovery, library analytics, and playlist curation workflows are exposed through the six typed MCP tools documented below.

---

## 3. Registered MCP Tools (`FR-1`–`FR-5`)

All tool parameters are validated with Pydantic v2 (`extra="forbid"`). Every text field retrieved from YouTube is stripped of NUL bytes, ANSI escape sequences, Unicode bidirectional overrides, and control characters, length-bounded by `MetadataSanitizer`, and marked `"untrusted_metadata": true`.

### 3.1 `find_similar_videos` (`FR-1`)

Computes deterministic video similarity using Unicode NFC normalization, $2\times$ title / $1\times$ description smoothed TF-IDF cosine similarity ($w_1=0.65$), tag Jaccard overlap ($w_2=0.25$), and `categoryId` match ($w_3=0.10$), dynamically re-weighting to $0.8667 / 0.1333$ when tags are missing (`ADR-004`).

- **Parameters:**

| Name | Type | Required | Default | Constraints |
|---|---|---|---|---|
| `video_ref` | `string` | Yes | — | Length `1..2048`; raw 11-char ID (`^[a-zA-Z0-9_-]{11}$`), `youtube.com/watch?v=...`, `youtu.be/...`, `/shorts/...`, `/embed/...`, `/live/...`, or `/v/...`. |
| `limit` | `integer` | No | `10` | `1..25`. |

- **Quota Cost:** `0` units if seed and candidates are cached (`cached_videos` 24h TTL); typically `102` units cold (`1` `videos.list` seed + `100` `search.list` + `1` `videos.list` batch up to 50 IDs).
- **Example Request:**
```json
{
  "video_ref": "https://youtu.be/vidPY000002",
  "limit": 5
}
```
- **Example Response:**
```json
{
  "seed_video_id": "vidPY000002",
  "results": [
    {
      "video_id": "vidPY000012",
      "title": "Testing Python Tasks",
      "channel_title": "Python Studio",
      "duration_seconds": 690,
      "similarity_score": 0.74215,
      "score_breakdown": {
        "tfidf": 0.680231,
        "tags": 0.8,
        "category": 1.0,
        "effective_weights": [0.65, 0.25, 0.1]
      },
      "matching_terms": ["asyncio", "python", "tasks"],
      "untrusted_metadata": true
    }
  ],
  "quota_used": 102,
  "remaining_daily_quota": 9898,
  "quota_warning": null
}
```

---

### 3.2 `find_similar_channels` (`FR-2`)

Aggregates channel description, keywords, Wikipedia topic categories (`topicDetails.topicCategories`), and recent uploads (`relatedPlaylists.uploads`) to rank topically similar channels.

- **Parameters:**

| Name | Type | Required | Default | Constraints |
|---|---|---|---|---|
| `channel_ref` | `string` | Yes | — | Length `1..2048`; 24-char `UC...` channel ID, `@handle`, `/channel/UC...`, or `/@handle` URL. |
| `limit` | `integer` | No | `10` | `1..20`. |

- **Quota Cost:** `1` unit (`channels.list`, `0` if within 7d `cached_channels` TTL) + `1` (`playlistItems.list`) + `1` (`videos.list`) + `100` (`search.list`) + `1` (`videos.list`) + `1` (`channels.list`) when uncached (`~105` units cold).
- **Example Request:**
```json
{
  "channel_ref": "@systems-lab",
  "limit": 5
}
```
- **Example Response:**
```json
{
  "seed_channel_id": "UCsynthetic001",
  "results": [
    {
      "channel_id": "UCsynthetic003",
      "title": "Database Desk",
      "handle": "@database-desk",
      "subscriber_count": 54000,
      "similarity_score": 0.6145,
      "matching_topics": ["technology", "distributed", "storage"],
      "avg_upload_duration_seconds": 908,
      "untrusted_metadata": true
    }
  ],
  "quota_used": 105,
  "remaining_daily_quota": 9793,
  "quota_warning": null
}
```

---

### 3.3 `get_recommendations` (`FR-3`)

Builds a recency-weighted TF-IDF User Interest Profile across the authenticated user's liked videos, subscriptions, and playlists, excludes seen videos from likes and playlists, and ranks unseen candidates with human-readable rationales.

- **Parameters:**

| Name | Type | Required | Default | Constraints |
|---|---|---|---|---|
| `limit` | `integer` | No | `10` | `1..25`. |
| `exclude_known_videos` | `boolean` | No | `true` | Literal `true` enforced by schema; seen videos are always excluded. |

- **Quota Cost:** `1` (`videos.list` likes) + `1` (`subscriptions.list`) + `1` (`playlists.list`) + `1` per user playlist (`playlistItems.list`) + `1` per subscribed channel upload list (`playlistItems.list`) + `100` (`search.list`) + batched `1`-unit `videos.list` calls.
- **Example Request:**
```json
{
  "limit": 5,
  "exclude_known_videos": true
}
```
- **Example Response:**
```json
{
  "profile_summary": {
    "top_topics": ["python", "asyncio", "distributed", "systems"],
    "preferred_categories": ["28"],
    "preferred_median_duration_seconds": 1125,
    "source_counts": {
      "likes": 4,
      "subscriptions": 3,
      "playlists": 2
    }
  },
  "recommendations": [
    {
      "video_id": "vidDS000013",
      "title": "Distributed Systems Quiz",
      "channel_id": "UCsynthetic001",
      "channel_title": "Systems Lab",
      "duration_seconds": 255,
      "relevance_score": 0.6312,
      "matching_terms": ["distributed", "systems"],
      "explanation": "Recommended because it matches interest topics (distributed, systems); from subscribed channel 'Systems Lab'.",
      "untrusted_metadata": true
    }
  ],
  "quota_used": 109,
  "remaining_daily_quota": 9684,
  "quota_warning": null
}
```

---

### 3.4 `analyze_user_engagement` (`FR-4`)

Analyzes the user's liked videos, subscriptions, and playlists across four dimensions: top channels & YouTube `categoryId` shares, monthly publication-time trends (`video.snippet.publishedAt`), strict ISO-8601 duration preferences (`Short <5m`, `Medium 5–20m`, `Long 20–60m`, `Deep-Dive >60m`), and zero-division-safe period-over-period comparisons. Empty collections return valid zero-state reports (`TQ-4`).

- **Parameters:**

| Name | Type | Required | Default | Constraints |
|---|---|---|---|---|
| `period_days` | `integer` | No | `30` | `7..365`. |
| `compare_previous_period` | `boolean` | No | `true` | Computes Period A vs. Period B deltas when `true`. |

- **Quota Cost:** `1` (`videos.list` likes) + `1` (`subscriptions.list`) + `1` (`playlists.list`) + `1` per user playlist (`playlistItems.list`) + `1` per 50 uncached playlist videos (`videos.list`).
- **Example Request:**
```json
{
  "period_days": 30,
  "compare_previous_period": true
}
```
- **Example Response:**
```json
{
  "liked_video_count": 4,
  "subscription_count": 3,
  "playlist_count": 2,
  "unique_video_count": 7,
  "missing_category_count": 0,
  "timestamp_source": "video.snippet.publishedAt",
  "top_channels": [
    {
      "channel_id": "UCsynthetic002",
      "channel_title": "Python Studio",
      "count": 3,
      "percentage": 42.86,
      "untrusted_metadata": true
    }
  ],
  "top_categories": [
    {
      "category_id": "28",
      "count": 7,
      "percentage": 100.0
    }
  ],
  "trends_over_time": [
    {
      "period": "2026-01",
      "video_count": 3,
      "top_category_id": "28",
      "category_counts": { "28": 3 }
    }
  ],
  "duration_preferences": {
    "valid_video_count": 7,
    "invalid_duration_count": 0,
    "mean_seconds": 1102.86,
    "median_seconds": 920.0,
    "min_seconds": 255,
    "max_seconds": 2520,
    "buckets": {
      "short_lt_5m": 1,
      "medium_5m_20m": 5,
      "long_20m_60m": 1,
      "deep_dive_gt_60m": 0
    }
  },
  "period_comparison": {
    "period_a": { "start_utc": "2026-10-04T00:00:00Z", "end_utc": "2026-11-03T00:00:00Z", "video_count": 0, "avg_duration_seconds": 0.0, "top_categories": {}, "top_channels": {} },
    "period_b": { "start_utc": "2026-11-03T00:00:00Z", "end_utc": "2026-12-03T00:00:00Z", "video_count": 0, "avg_duration_seconds": 0.0, "top_categories": {}, "top_channels": {} },
    "volume_absolute_delta": 0,
    "volume_percentage_delta": null,
    "volume_percentage_delta_display": "N/A (new from zero)",
    "avg_duration_absolute_delta": 0.0,
    "avg_duration_percentage_delta": null,
    "avg_duration_percentage_delta_display": "N/A (new from zero)",
    "category_deltas": [],
    "channel_deltas": []
  },
  "quota_used": 6,
  "remaining_daily_quota": 9678,
  "quota_warning": null
}
```

---

### 3.5 `propose_playlist` (`FR-5`, Phase 1 — Read-Only Draft)

Filters candidate videos by strict ISO-8601 duration and ISO 639-1 language, optimizes relevance within `max_total_duration_minutes * 60` via bounded 0/1 knapsack dynamic programming, and stores a `PENDING` draft in SQLite (`pending_playlists`) with a 15-minute cryptographic `confirmation_token`. **Makes zero YouTube write calls.**

- **Parameters:**

| Name | Type | Required | Default | Constraints |
|---|---|---|---|---|
| `topic` | `string` | Yes | — | Length `1..150`. |
| `max_total_duration_minutes` | `integer` | Yes | — | `5..600`. |
| `max_video_duration_minutes` | `integer \| null` | No | `null` | `1..240` when supplied. |
| `language` | `string \| null` | No | `null` | Pattern `^[A-Za-z]{2}$` (ISO 639-1, e.g., `"en"`). |

- **Quota Cost:** `100` (`search.list`) + `1` per 50 uncached candidates (`videos.list`); **0 write units**.
- **Example Request:**
```json
{
  "topic": "python",
  "max_total_duration_minutes": 55,
  "max_video_duration_minutes": 45,
  "language": "en"
}
```
- **Example Response:**
```json
{
  "confirmation_token": "urlsafe-random-32-byte-token",
  "expires_at": "2026-12-03T18:15:00Z",
  "topic": "python",
  "proposed_videos": [
    {
      "video_id": "vidPY000002",
      "title": "Python Asyncio Practical Patterns",
      "channel_title": "Python Studio",
      "duration_seconds": 2520,
      "language": "en",
      "relevance_score": 0.892,
      "untrusted_metadata": true
    },
    {
      "video_id": "vidPY000012",
      "title": "Testing Python Tasks",
      "channel_title": "Python Studio",
      "duration_seconds": 690,
      "language": "en",
      "relevance_score": 0.841,
      "untrusted_metadata": true
    }
  ],
  "total_duration_seconds": 3210,
  "estimated_write_quota_cost": 150,
  "requires_explicit_user_confirmation": true,
  "quota_used": 101,
  "remaining_daily_quota": 9577,
  "quota_warning": null
}
```

---

### 3.6 `confirm_playlist` (`FR-5`, Phase 2 — Explicit Write Gate)

Executes `playlists.insert` (`50` units) and $N \times$ `playlistItems.insert` (`50N` units) **only** after verifying a single-use, non-expired `PENDING` `confirmation_token`, `user_confirmed=True`, and sufficient daily quota via `QuotaGuard.preflight_check(50 + 50N)`. Rejects expired, unknown, replayed, or unconfirmed calls with `CONFIRMATION_REQUIRED` (`ADR-005`). No delete operations exist (`NFR-SAFE-2`).

- **Parameters:**

| Name | Type | Required | Default | Constraints |
|---|---|---|---|---|
| `confirmation_token` | `string` | Yes | — | Length `1..256`; token from `propose_playlist` (15-min TTL, single-use). |
| `playlist_title` | `string` | Yes | — | Length `1..150`. |
| `user_confirmed` | `boolean` | No | `false` | Must explicitly be `true`; any other value raises `CONFIRMATION_REQUIRED`. |
| `playlist_description` | `string` | No | `""` | Length `0..5000`. |
| `privacy_status` | `string` | No | `"private"` | Enum: `"private"`, `"unlisted"`, or `"public"`. |

- **Quota Cost:** `50 + 50 * N` units (verified atomically before creating an empty or partial playlist).
- **Example Request:**
```json
{
  "confirmation_token": "urlsafe-random-32-byte-token",
  "user_confirmed": true,
  "playlist_title": "Python Asyncio Study List",
  "playlist_description": "Curated offline-safe study playlist.",
  "privacy_status": "private"
}
```
- **Example Response:**
```json
{
  "status": "COMPLETED",
  "playlist_id": "PLmockcreated001",
  "playlist_url": "https://www.youtube.com/playlist?list=PLmockcreated001",
  "title": "Python Asyncio Study List",
  "privacy_status": "private",
  "items_added": 2,
  "quota_used": 150,
  "remaining_daily_quota": 9427,
  "quota_warning": null
}
```

---

## 4. HTTP Health & OpenAPI Endpoints (`SE-7`)

The FastAPI server binds to `HOST:PORT` (`127.0.0.1:8000` by default) and exposes three HTTP routes documented in [docs/openapi.json](openapi.json):

| Method & Path | Response Codes | Description |
|---|---|---|
| `GET /api/v1/health` | `200 OK`, `503 Service Unavailable` | Verifies SQLite `PRAGMA journal_mode=wal` and returns `status`, `service`, `version`, `journal_mode`, `daily_quota_budget`, and `remaining_quota` at zero YouTube API cost. Returns `503` (`"status": "degraded"`) if WAL mode is inactive or SQLite is unreachable. |
| `GET /openapi.json` | `200 OK` | Live OpenAPI `3.1.0` JSON schema matching [docs/openapi.json](openapi.json). |
| `GET /docs` | `200 OK` | Interactive Swagger UI for the HTTP endpoints. |

---

## 5. Error Contract (`YouTubeMCPError`)

All domain failures return `CallToolResult(isError=True)` with JSON-serialized `ToolErrorPayload` (`error_code`, `message`, `remediation`) and zero stack traces, API keys, or OAuth tokens (`ADR-001`, `ADR-003`):

| Exception Class | `error_code` | Trigger | Safe Remediation |
|---|---|---|---|
| `InvalidVideoIdentifierError` | `INVALID_IDENTIFIER` | Malformed video/channel URL, handle, ID, or ISO 639-1 code | Provide a valid YouTube URL, 11-char video ID, `@handle`, or 24-char `UC...` channel ID. |
| `VideoUnavailableError` | `VIDEO_UNAVAILABLE` | Private, deleted, or nonexistent video/channel | Verify the resource is public/accessible and retry with another ID. |
| `QuotaBudgetExceededError` | `QUOTA_BUDGET_EXCEEDED` | Pre-flight `used + estimated > daily_budget` or upstream HTTP 403 `quotaExceeded` | Wait for UTC midnight quota reset, reduce scope, or use cached entries. |
| `ConfirmationRequiredError` | `CONFIRMATION_REQUIRED` | `user_confirmed != true`, unknown/expired (>15m)/replayed token | Re-run `propose_playlist` and obtain explicit human confirmation before calling `confirm_playlist`. |
| `OAuthReauthorizationRequiredError` | `OAUTH_REAUTH_REQUIRED` | Missing credentials or expired 7-day Testing refresh token (`invalid_grant`) | Re-run the local OAuth 2.0 consent flow to issue a fresh refresh token. |
| `YouTubeSignupRequiredError` | `YOUTUBE_SIGNUP_REQUIRED` | Google account has no initialized YouTube channel | Create a YouTube channel on the authenticated Google account before creating playlists. |
| Unexpected exception fallback | `INTERNAL_ERROR` | Unhandled runtime error (logged internally to `stderr`) | Check the request parameters and inspect `stderr` server logs. |

---

## 6. Two-Phase `FR-5` Safety & Prompt-Injection Invariants (`ADR-005`)

1. **Untrusted Data Tagging:** All video/channel strings carry `"untrusted_metadata": true` after `MetadataSanitizer` strips `\x00`, ANSI escapes, bidi overrides (`U+202A`–`U+202E`, `U+2066`–`U+2069`), and control characters.
2. **Server-Side Token Lock:** `propose_playlist` persists the exact selected `video_id` list and `50 + 50N` cost in SQLite `pending_playlists` (`status = "PENDING"`, 15-minute TTL). Untrusted video titles or descriptions cannot inject items, alter constraints, or satisfy `user_confirmed=True`.
3. **One-Way Transitions:** `confirm_playlist` transitions `PENDING -> COMPLETED` (or `EXPIRED` / `FAILED`) atomically inside a `BEGIN IMMEDIATE` transaction so tokens cannot be replayed.
