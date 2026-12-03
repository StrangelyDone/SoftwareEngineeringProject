"""Permanent regression tests for resolved defects (`TQ-8`)."""

from __future__ import annotations

import importlib
from contextlib import closing
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from scripts import validate_brain
from youtube_mcp.db import check_wal_health, get_connection, init_db, utc_today_str
from youtube_mcp.exceptions import QuotaBudgetExceededError
from youtube_mcp.models import VideoMetadata
from youtube_mcp.providers.mock import FixtureMockProvider
from youtube_mcp.quota_guard import QuotaGuard
from youtube_mcp.repository import SQLiteRepository
from youtube_mcp.services.playlist import PlaylistProposalRequest, PlaylistService


def test_regression_issue_58_check_wal_health_clamping_and_utc_day_rollover(
    tmp_path: Path,
) -> None:
    """Regression test for Issue #58 (DEF-001).

    Verifies:
    1. `check_wal_health()` clamps `remaining_quota` to 0 when today's UTC usage
       exceeds `daily_quota_budget` (using dynamic `utc_today_str()`).
    2. Previous-day quota rows (e.g. yesterday's `date_utc` with 12000 units)
       do not leak into today's `used_today` or `remaining_quota` across UTC rollover.
    """
    db_path = tmp_path / "regression_58.db"
    init_db(db_path)

    today_dt = datetime.now(UTC)
    today_utc = utc_today_str()
    yesterday_utc = (today_dt - timedelta(days=1)).strftime("%Y-%m-%d")
    tomorrow_utc = (today_dt + timedelta(days=1)).strftime("%Y-%m-%d")

    with closing(get_connection(db_path)) as conn, conn:
        # Previous day exceeded daily quota; must never pollute today's budget.
        conn.execute(
            """
            INSERT INTO quota_ledger
                (date_utc, endpoint, units_cost, workflow_context, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (yesterday_utc, "search.list", 12000, "yesterday-seed", f"{yesterday_utc}T23:59:00Z"),
        )

    # On today's UTC date, yesterday's 12000-unit row must not leak into used_today.
    clean_today = check_wal_health(10000, db_path)
    assert clean_today == {
        "journal_mode": "wal",
        "daily_quota_budget": 10000,
        "used_today": 0,
        "remaining_quota": 10000,
    }

    # Explicit date_utc override still reads yesterday's row and clamps remaining_quota to 0.
    yesterday_health = check_wal_health(10000, db_path, date_utc=yesterday_utc)
    assert yesterday_health == {
        "journal_mode": "wal",
        "daily_quota_budget": 10000,
        "used_today": 12000,
        "remaining_quota": 0,
    }

    # Seed today's UTC date above budget and verify clamping + next-day rollover isolation.
    with closing(get_connection(db_path)) as conn, conn:
        conn.execute(
            """
            INSERT INTO quota_ledger
                (date_utc, endpoint, units_cost, workflow_context, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (today_utc, "search.list", 12000, "today-overage", f"{today_utc}T00:05:00Z"),
        )

    over_today = check_wal_health(10000, db_path)
    assert over_today == {
        "journal_mode": "wal",
        "daily_quota_budget": 10000,
        "used_today": 12000,
        "remaining_quota": 0,
    }

    # Next UTC day starts fresh at 0 used / full budget.
    rolled_over = check_wal_health(10000, db_path, date_utc=tomorrow_utc)
    assert rolled_over == {
        "journal_mode": "wal",
        "daily_quota_budget": 10000,
        "used_today": 0,
        "remaining_quota": 10000,
    }


def test_regression_issue_28_scripts_package_importable() -> None:
    """Regression test for Issue #28 (DEF-002): `scripts.*` remains importable under pytest."""
    for module_name in (
        "scripts.validate_brain",
        "scripts.validate_skills",
        "scripts.validate_adrs",
        "scripts.run_local_check",
    ):
        module = importlib.import_module(module_name)
        assert module is not None


def test_regression_issue_8_brain_validator_ignores_code_and_comments(
    tmp_path: Path,
) -> None:
    """Regression test for Issue #8 (DEF-003): code/comments must not trigger broken wikilinks."""
    brain_dir = tmp_path / "brain"
    resources_dir = brain_dir / "resources"
    resources_dir.mkdir(parents=True)
    note_path = resources_dir / "sample-note.md"
    note_path.write_text(
        "---\n"
        'title: "Sample Note"\n'
        'author: "Tester"\n'
        "created: 2026-11-28\n"
        "tags: [test]\n"
        "type: resource\n"
        "---\n\n"
        "<!-- [[non-existent-html-comment]] -->\n"
        "%% [[non-existent-obsidian-comment]] %%\n"
        "`[[non-existent-inline-code]]`\n"
        "```markdown\n"
        "[[non-existent-fenced-block]]\n"
        "```\n"
        "Valid self-link: [[sample-note]]\n",
        encoding="utf-8",
    )

    # Temporarily validate against the synthetic brain root.
    original_root = validate_brain.BRAIN_ROOT
    try:
        validate_brain.BRAIN_ROOT = brain_dir
        valid_targets = validate_brain.build_valid_targets([note_path])
        assert validate_brain.validate_note(note_path, valid_targets) == []

        broken_note = resources_dir / "broken-note.md"
        broken_note.write_text(
            "---\n"
            'title: "Broken Note"\n'
            'author: "Tester"\n'
            "created: 2026-11-28\n"
            "tags: [test]\n"
            "type: resource\n"
            "---\n\n"
            "<!-- [[ignored-comment]] -->\n"
            "Real broken link: [[does-not-exist]]\n",
            encoding="utf-8",
        )
        errors = validate_brain.validate_note(broken_note, valid_targets)
        assert len(errors) == 1
        assert ":10:" in errors[0]
        assert "does-not-exist" in errors[0]
    finally:
        validate_brain.BRAIN_ROOT = original_root


def test_regression_issue_73_playlist_preflight_respects_injected_now_date(
    tmp_path: Path,
) -> None:
    """Regression test for Issue #73 (DEF-004).

    Verifies `PlaylistService.propose_playlist` and `confirm_playlist` pass `now`'s
    UTC date (`date_utc`) to `QuotaGuard.preflight_check` and `remaining_budget`
    even when `now` differs from the wall-clock UTC date.
    """
    repo = SQLiteRepository(tmp_path / "reg73.db")
    repo.initialize_schema()
    guard = QuotaGuard(repo, daily_quota_budget=10_000)
    fixtures_dir = Path(__file__).resolve().parent / "fixtures"
    provider = FixtureMockProvider(fixtures_dir)
    service = PlaylistService(provider=provider, quota_guard=guard, repo=repo)

    past_t0 = datetime(2026, 11, 28, 12, 0, 0, tzinfo=UTC)
    candidates = [
        VideoMetadata(
            video_id="vidDS000001",
            title="Distributed Systems",
            duration_iso="PT10M00S",
            default_language="en",
        )
    ]
    proposal = service.propose_playlist(
        PlaylistProposalRequest(topic="systems", max_total_duration_minutes=20, language="en"),
        candidates=candidates,
        now=past_t0,
    )
    assert proposal.estimated_write_quota_cost == 100

    # Exhaust quota specifically on `past_t0` UTC date (2026-11-28), not today.
    repo.record_quota_usage("search.list", 9_950, "exhaust-past-day", now=past_t0)

    with pytest.raises(QuotaBudgetExceededError):
        service.confirm_playlist(
            confirmation_token=proposal.confirmation_token,
            user_confirmed=True,
            playlist_title="Blocked Past Day",
            now=past_t0 + timedelta(minutes=1),
        )
