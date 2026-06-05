from datetime import datetime, timezone

from oss_evidence_kit.analyze import analyze_snapshot
from oss_evidence_kit.models import RepoRef, RepoSnapshot


def test_analyze_snapshot_rates_strong_project():
    snapshot = RepoSnapshot(
        ref=RepoRef("example", "project"),
        description="Useful OSS project",
        stars=1500,
        forks=180,
        watchers=40,
        default_branch="main",
        primary_language="Python",
        license_name="MIT",
        topics=["cli", "oss"],
        pushed_at="2026-05-20T00:00:00Z",
        homepage="https://example.org",
        contributors=12,
        recent_commits=100,
        recent_releases=4,
        sampled_closed_prs=50,
        sampled_closed_issues=30,
    )

    report = analyze_snapshot(snapshot, now=datetime(2026, 6, 1, tzinfo=timezone.utc))

    assert report.rating == "strong"
    assert report.score >= 80
    assert any("stars" in item for item in report.strengths)


def test_analyze_snapshot_flags_missing_license_and_adoption():
    snapshot = RepoSnapshot(
        ref=RepoRef("example", "tiny"),
        description="Small project",
        stars=0,
        forks=0,
        pushed_at="2025-01-01T00:00:00Z",
        contributors=1,
        recent_commits=1,
    )

    report = analyze_snapshot(snapshot, now=datetime(2026, 6, 1, tzinfo=timezone.utc))

    assert report.rating in {"needs_evidence", "early"}
    assert any("license" in gap.lower() for gap in report.gaps)
    assert any("adoption" in gap.lower() for gap in report.gaps)
