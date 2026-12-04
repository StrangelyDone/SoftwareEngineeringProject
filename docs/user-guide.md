# End-User & Local Setup Guide (`SE-7`)

This guide explains how to install, configure, verify offline, and connect the **YouTube Video Intelligence MCP Server** to VS Code MCP or Claude Desktop.

---

## 1. Prerequisites

- **Python 3.11+** (tested on Python `3.11`–`3.14`)
- **Git**
- *(Optional, for live YouTube API usage only)* A Google Cloud project with the **YouTube Data API v3** enabled and a Google account that has an initialized **YouTube channel** (required for `FR-5` playlist creation).

> **Offline / CI Mode:** If no YouTube credentials are configured, the server automatically runs against `FixtureMockProvider` and sanitized fixtures in `tests/fixtures/` with zero network calls.

---

## 2. Local Installation

```bash
git clone <repository-url>
cd youtube-mcp
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -e ".[dev]"
```

Verify the offline test suite and 5-step `local-check` workflow before configuring live credentials:

```bash
pytest -v
python scripts/run_local_check.py
```

`run_local_check.py` verifies Python 3.11+, dependency installation, `ruff`, `pytest`, repository validators (`validate_skills.py`, `check_brain.py`, `validate_adrs.py`), loopback startup on `127.0.0.1`, `GET /api/v1/health`, `GET /openapi.json`, and clean teardown of temporary SQLite files.

---

## 3. Google Cloud & OAuth 2.0 Setup (For Live Usage)

1. Open [Google Cloud Console](https://console.cloud.google.com/) and select **one** project (`CON-3`: default quota is **10,000 units/day**; do not create extra projects to bypass quota).
2. Enable **YouTube Data API v3**.
3. Under **APIs & Services → Credentials**:
   - Create an **API Key** for public read-only requests (`FR-1`, `FR-2`).
   - Create an **OAuth 2.0 Client ID** (Desktop app or Web server with `access_type=offline`) for personalized/write features (`FR-3`, `FR-4`, `FR-5`).
4. Under **OAuth consent screen** (Testing mode):
   - Add your Google account under **Test users**.
   - Request only the minimal scopes required:
     - `https://www.googleapis.com/auth/youtube.readonly` (`FR-3`, `FR-4`)
     - `https://www.googleapis.com/auth/youtube` (or `https://www.googleapis.com/auth/youtube.force-ssl`) for `FR-5` playlist creation.
   - **7-Day Refresh Token Expiry (`TQ-4`):** Google Cloud OAuth apps in `Testing` publishing status issue refresh tokens that expire after **7 days**. When expired, re-run your local OAuth consent flow to regenerate the token JSON file.
5. Ensure the signed-in Google account has an active YouTube channel at `youtube.com` (otherwise `playlists.insert` returns `youtubeSignupRequired`).
6. Configure `YOUTUBE_OAUTH_CLIENT_ID`, `YOUTUBE_OAUTH_CLIENT_SECRET`, and (optionally) `YOUTUBE_OAUTH_TOKEN_PATH` in `.env`, then run the one-time local OAuth login helper:
   ```bash
   python scripts/oauth_login.py
   ```
   This starts a temporary loopback HTTP server on `127.0.0.1` (`port=0`), opens Google's OAuth 2.0 consent prompt with `access_type=offline` and `prompt=consent` for `youtube.readonly` and `youtube.force-ssl`, exchanges the code after verifying `state`, and writes the git-ignored token JSON (defaulting to `token.json`) with `0o600` permissions on POSIX.

---

## 4. Environment Configuration (`.env`)

Copy `.env.example` to `.env` (`.env` is git-ignored; **never commit `.env`, API keys, or OAuth tokens**):

```bash
cp .env.example .env
```

All supported environment variables (`src/youtube_mcp/config.py`):

| Variable | Default | Description |
|---|---|---|
| `YOUTUBE_API_KEY` | `None` | Google Cloud API key for public YouTube Data API v3 calls. |
| `YOUTUBE_OAUTH_CLIENT_ID` | `None` | Google OAuth 2.0 Client ID (`FR-3`–`FR-5`). |
| `YOUTUBE_OAUTH_CLIENT_SECRET` | `None` | Google OAuth 2.0 Client Secret (`FR-3`–`FR-5`). |
| `YOUTUBE_OAUTH_TOKEN_PATH` | `None` | Local git-ignored JSON file storing `access_token`, `refresh_token`, and `expires_at`. |
| `DAILY_QUOTA_BUDGET` | `10000` | Daily quota ceiling enforced atomically in SQLite `quota_ledger`. |
| `SOFT_WARNING_THRESHOLD_UNITS` | `300` | Emits a non-blocking `quota_warning` when an operation estimates `>300` units (`ADR-006`). |
| `MAX_SEARCH_PAGES` | `2` | Maximum uncached `search.list` pages allowed per workflow (`100` units/page). |
| `DATABASE_URL` | `sqlite:///data/youtube_mcp.db` | Local SQLite 3 WAL-mode database path (must reside on a local filesystem, not NFS/SMB). |
| `LOG_LEVEL` | `INFO` | Logging verbosity (`CRITICAL`, `ERROR`, `WARNING`, `INFO`, `DEBUG`, `NOTSET`); logged to `stderr` only. |
| `HOST` | `127.0.0.1` | Loopback bind address for FastAPI (`GET /api/v1/health`, `/openapi.json`, `/docs`). |
| `PORT` | `8000` | Port for FastAPI / Streamable HTTP ASGI server. |
| `LIVE_MAX_RETRIES` | `3` | Maximum bounded exponential backoff retries on HTTP `429` / `5xx`. |

---

## 5. Connecting MCP Clients (`stdio` Transport)

The MCP server runs cleanly over `stdio` via `python -m youtube_mcp.server` or the installed `youtube-mcp` console script (zero `stdout` log pollution).

### Option A: VS Code MCP (`.vscode/mcp.json`)

```json
{
  "servers": {
    "youtube-video-intelligence": {
      "type": "stdio",
      "command": "${workspaceFolder}/.venv/bin/python",
      "args": ["-m", "youtube_mcp.server"],
      "env": {
        "DATABASE_URL": "sqlite:///${workspaceFolder}/data/youtube_mcp.db",
        "LOG_LEVEL": "INFO"
      }
    }
  }
}
```

### Option B: GitHub Copilot / VS Code Copilot CLI (`~/.copilot/mcp-config.json`)

```json
{
  "mcpServers": {
    "youtube-video-intelligence": {
      "type": "stdio",
      "command": "/absolute/path/to/youtube-mcp/.venv/bin/python",
      "args": ["-m", "youtube_mcp.server"],
      "env": {
        "DATABASE_URL": "sqlite:////absolute/path/to/youtube-mcp/data/youtube_mcp.db",
        "LOG_LEVEL": "INFO"
      }
    }
  }
}
```

### Option C: Claude Desktop (`claude_desktop_config.json`)

```json
{
  "mcpServers": {
    "youtube-video-intelligence": {
      "command": "/absolute/path/to/youtube-mcp/.venv/bin/youtube-mcp",
      "args": [],
      "env": {
        "DATABASE_URL": "sqlite:////absolute/path/to/youtube-mcp/data/youtube_mcp.db",
        "DAILY_QUOTA_BUDGET": "10000",
        "LOG_LEVEL": "INFO"
      }
    }
  }
}
```

*(Optionally start the HTTP health and OpenAPI server with `.venv/bin/uvicorn youtube_mcp.server:app --host 127.0.0.1 --port 8000` and inspect `http://127.0.0.1:8000/api/v1/health` or `http://127.0.0.1:8000/docs`.)*

---

## 6. Example Conversational Prompts

- **`FR-1` (Similar Videos):** *"Find the top 5 videos similar to `https://youtu.be/dQw4w9WgXcQ` and show matching terms."*
- **`FR-2` (Similar Channels):** *"Find channels similar to `@systems-lab` and list their shared topics."*
- **`FR-3` (Personalized Recommendations):** *"Recommend 5 unseen videos based on my liked videos, subscriptions, and playlists, and explain why each was picked."*
- **`FR-4` (Engagement Analysis):** *"Analyze my YouTube engagement over the last 30 days compared to the previous 30 days, including my duration preferences."*
- **`FR-5` / `SK-5` (`video-to-playlist`):** *"Use `video-to-playlist` on `dQw4w9WgXcQ` to propose an English playlist under 45 minutes with no video over 15 minutes. Wait for my approval before creating it."*

---

## 7. Troubleshooting

| Symptom / `error_code` | Cause | Resolution |
|---|---|---|
| `QUOTA_BUDGET_EXCEEDED` (`quotaExceeded`) | Daily `10,000`-unit limit reached in `quota_ledger` or Google Cloud project | Wait for UTC midnight quota reset, reduce `limit`, or rely on warm SQLite cache hits (`24h` video / `7d` channel TTL). |
| `YOUTUBE_SIGNUP_REQUIRED` (`youtubeSignupRequired`) | Authenticated Google account has no YouTube channel | Open YouTube while signed in with that account, create a channel, and re-run `propose_playlist` → `confirm_playlist`. |
| `OAUTH_REAUTH_REQUIRED` (`invalid_grant`) | OAuth token missing or 7-day Testing-mode refresh token expired | Re-run `python scripts/oauth_login.py` to regenerate the git-ignored token JSON at `YOUTUBE_OAUTH_TOKEN_PATH` (default `token.json`). |
| `INVALID_IDENTIFIER` | Malformed video URL/ID, channel ID/`@handle`, or ISO 639-1 code | Pass a valid 11-char video ID, `youtube.com`/`youtu.be` URL, `@handle`, 24-char `UC...` ID, or 2-letter code like `en`. |
| `VIDEO_UNAVAILABLE` | Video/channel is private, deleted, or missing | Retry with a public, accessible video or channel identifier. |
| `CONFIRMATION_REQUIRED` | `user_confirmed` was not `true`, or token expired (>15m) / already used | Run `propose_playlist` again to obtain a fresh `confirmation_token`, then explicitly confirm creation. |
