"""Scheduled live YouTube Data API v3 smoke test (`TQ-5`, `NFR-SEC-1`).

Never runs in pull-request CI (`pyproject.toml` deselects `live_api` by default).
Executes at most one read-only `videos.list` call (1 quota unit) under a hard
50-unit SQLite `QuotaGuard` cap when `YOUTUBE_API_KEY` is explicitly provided.
"""

from __future__ import annotations

import os
from pathlib import Path

import pytest

from youtube_mcp.exceptions import QuotaBudgetExceededError
from youtube_mcp.providers.live import LiveYouTubeProvider
from youtube_mcp.quota_guard import QuotaGuard, QuotaOperation
from youtube_mcp.repository import SQLiteRepository

pytestmark = pytest.mark.live_api

_MAX_SMOKE_BUDGET = 50
_PUBLIC_SMOKE_VIDEO_ID = "dQw4w9WgXcQ"


@pytest.mark.live_api
def test_live_youtube_videos_list_smoke_under_strict_quota_cap(tmp_path: Path) -> None:
    """Verify 1-unit read-only `videos.list` + pre-flight over-budget guard (`TQ-5`)."""
    api_key = os.getenv("YOUTUBE_API_KEY", "").strip()
    if not api_key:
        pytest.skip("YOUTUBE_API_KEY is not set; skipping live YouTube API smoke test.")

    raw_budget = os.getenv("DAILY_QUOTA_BUDGET", str(_MAX_SMOKE_BUDGET)).strip()
    try:
        configured_budget = int(raw_budget)
    except ValueError:
        configured_budget = _MAX_SMOKE_BUDGET
    capped_budget = max(1, min(configured_budget, _MAX_SMOKE_BUDGET))

    repo = SQLiteRepository(tmp_path / "live_smoke.db")
    repo.initialize_schema()
    guard = QuotaGuard(repo, daily_quota_budget=capped_budget)

    estimated = guard.estimate_cost([QuotaOperation("videos.list", count=1, cached=False)])
    assert estimated == 1
    decision = guard.preflight_check(estimated, "TQ-5:live_smoke_videos_list")
    assert decision.allowed is True

    with LiveYouTubeProvider(api_key=api_key) as provider:
        videos = provider.get_videos([_PUBLIC_SMOKE_VIDEO_ID])

    guard.commit_usage("videos.list", estimated, "TQ-5:live_smoke_videos_list")

    assert len(videos) == 1
    assert videos[0].video_id == _PUBLIC_SMOKE_VIDEO_ID
    assert videos[0].title.strip() != ""
    assert guard.remaining_budget() == capped_budget - 1

    # Verify a simulated high-cost search call (100 units) is rejected BEFORE calling the API.
    with pytest.raises(QuotaBudgetExceededError):
        guard.preflight_check(100, "TQ-5:simulated_over_budget_search")
