from __future__ import annotations

from datetime import datetime, timezone

from .models import EvidenceReport, RepoSnapshot, ScoreItem, parse_iso_datetime


def analyze_snapshot(snapshot: RepoSnapshot, now: datetime | None = None) -> EvidenceReport:
    current_time = now or datetime.now(timezone.utc)
    score_items = [
        _availability_score(snapshot),
        _maintenance_score(snapshot, current_time),
        _usage_score(snapshot),
        _governance_score(snapshot),
    ]
    score = sum(item.points for item in score_items)
    rating = _rating(score)
    strengths = _strengths(snapshot, current_time)
    gaps = _gaps(snapshot, current_time)
    return EvidenceReport(
        snapshot=snapshot,
        score=score,
        rating=rating,
        score_items=score_items,
        strengths=strengths,
        gaps=gaps,
        suggested_application_points=_application_points(snapshot, rating, strengths, gaps),
    )


def _availability_score(snapshot: RepoSnapshot) -> ScoreItem:
    points = 0
    evidence = []
    if not snapshot.private:
        points += 8
        evidence.append("public repository")
    if not snapshot.archived and not snapshot.disabled:
        points += 7
        evidence.append("repository is active")
    if snapshot.description:
        points += 5
        evidence.append("description is present")
    return ScoreItem("Public availability", points, 20, ", ".join(evidence) or "limited public signal")


def _maintenance_score(snapshot: RepoSnapshot, now: datetime) -> ScoreItem:
    points = 0
    evidence = []
    pushed_at = parse_iso_datetime(snapshot.pushed_at)
    if pushed_at:
        days_since_push = (now - pushed_at).days
        if days_since_push <= 30:
            points += 12
            evidence.append("pushed within 30 days")
        elif days_since_push <= 90:
            points += 9
            evidence.append("pushed within 90 days")
        elif days_since_push <= 365:
            points += 5
            evidence.append("pushed within 365 days")
    if snapshot.recent_commits >= 20:
        points += 7
        evidence.append("20+ sampled commits")
    elif snapshot.recent_commits >= 5:
        points += 5
        evidence.append("5+ sampled commits")
    elif snapshot.recent_commits > 0:
        points += 2
        evidence.append("some sampled commits")
    if snapshot.sampled_closed_prs >= 10:
        points += 6
        evidence.append("10+ closed sampled pull requests")
    elif snapshot.sampled_closed_prs > 0:
        points += 3
        evidence.append("closed sampled pull requests")
    if snapshot.sampled_closed_issues > 0:
        points += 5
        evidence.append("closed sampled issues")
    return ScoreItem("Maintenance activity", min(points, 30), 30, ", ".join(evidence) or "little public activity")


def _usage_score(snapshot: RepoSnapshot) -> ScoreItem:
    points = 0
    evidence = []
    if snapshot.stars >= 1000:
        points += 15
        evidence.append("1,000+ stars")
    elif snapshot.stars >= 100:
        points += 10
        evidence.append("100+ stars")
    elif snapshot.stars >= 10:
        points += 5
        evidence.append("10+ stars")
    elif snapshot.stars > 0:
        points += 2
        evidence.append("some stars")
    if snapshot.forks >= 100:
        points += 8
        evidence.append("100+ forks")
    elif snapshot.forks >= 10:
        points += 5
        evidence.append("10+ forks")
    elif snapshot.forks > 0:
        points += 2
        evidence.append("some forks")
    if snapshot.watchers >= 20:
        points += 4
        evidence.append("20+ watchers")
    elif snapshot.watchers > 0:
        points += 2
        evidence.append("some watchers")
    if snapshot.topics:
        points += 3
        evidence.append("topics present")
    return ScoreItem("Usage and ecosystem signal", min(points, 30), 30, ", ".join(evidence) or "usage evidence is thin")


def _governance_score(snapshot: RepoSnapshot) -> ScoreItem:
    points = 0
    evidence = []
    if snapshot.license_name:
        points += 6
        evidence.append(f"license: {snapshot.license_name}")
    if snapshot.recent_releases > 0:
        points += 4
        evidence.append("release history")
    if snapshot.contributors >= 5:
        points += 4
        evidence.append("5+ contributors")
    elif snapshot.contributors > 1:
        points += 2
        evidence.append("multiple contributors")
    if snapshot.default_branch:
        points += 2
        evidence.append(f"default branch: {snapshot.default_branch}")
    if snapshot.primary_language:
        points += 2
        evidence.append(f"language: {snapshot.primary_language}")
    if snapshot.homepage:
        points += 2
        evidence.append("homepage present")
    return ScoreItem("Governance and project shape", min(points, 20), 20, ", ".join(evidence) or "governance signal is thin")


def _rating(score: int) -> str:
    if score >= 80:
        return "strong"
    if score >= 60:
        return "promising"
    if score >= 35:
        return "early"
    return "needs_evidence"


def _strengths(snapshot: RepoSnapshot, now: datetime) -> list[str]:
    strengths: list[str] = []
    pushed_at = parse_iso_datetime(snapshot.pushed_at)
    if pushed_at and (now - pushed_at).days <= 90:
        strengths.append("Recent commits suggest the project is actively maintained.")
    if snapshot.stars >= 100:
        strengths.append(f"{snapshot.stars:,} stars provide visible public usage signal.")
    elif snapshot.stars > 0:
        strengths.append(f"{snapshot.stars:,} stars provide an early public usage signal.")
    if snapshot.forks >= 10:
        strengths.append(f"{snapshot.forks:,} forks suggest downstream interest or reuse.")
    if snapshot.sampled_closed_prs > 0:
        strengths.append("Closed pull requests show review or integration activity.")
    if snapshot.sampled_closed_issues > 0:
        strengths.append("Closed issues show triage or support activity.")
    if snapshot.license_name:
        strengths.append(f"The repository declares a license ({snapshot.license_name}).")
    if snapshot.contributors > 1:
        strengths.append(f"{snapshot.contributors:,} sampled contributors indicate collaboration beyond one account.")
    return strengths or ["The repository has a public GitHub presence that can be reviewed."]


def _gaps(snapshot: RepoSnapshot, now: datetime) -> list[str]:
    gaps: list[str] = []
    pushed_at = parse_iso_datetime(snapshot.pushed_at)
    if not pushed_at:
        gaps.append("No recent push timestamp was available from the API response.")
    elif (now - pushed_at).days > 90:
        gaps.append("Recent maintenance evidence is weak because the latest push is older than 90 days.")
    if snapshot.stars < 10:
        gaps.append("Public adoption evidence is thin; add other honest evidence such as downloads, users, or ecosystem mentions.")
    if not snapshot.license_name:
        gaps.append("No license was detected; add one before calling the project open source.")
    if snapshot.recent_releases == 0:
        gaps.append("No recent release records were sampled; explain release practice or add tagged releases if appropriate.")
    if snapshot.contributors <= 1:
        gaps.append("Contributor evidence is thin; clarify maintainer role with direct responsibilities and repository access.")
    if snapshot.archived or snapshot.disabled:
        gaps.append("The repository is archived or disabled, which weakens active maintainer claims.")
    return gaps


def _application_points(
    snapshot: RepoSnapshot,
    rating: str,
    strengths: list[str],
    gaps: list[str],
) -> list[str]:
    points = [
        f"Repository: {snapshot.ref.slug} ({snapshot.raw_urls.get('repository', snapshot.ref.html_url)}).",
        f"Readiness rating: {rating}; score {snapshot_score_hint(rating)}.",
        "Maintainer role: describe your exact responsibilities, such as release ownership, PR review, issue triage, roadmap, documentation, security response, or community support.",
    ]
    if snapshot.description:
        points.append(f"Project description: {snapshot.description}")
    if snapshot.primary_language:
        points.append(f"Primary language: {snapshot.primary_language}.")
    if strengths:
        points.append("Best public evidence: " + " ".join(strengths[:3]))
    if gaps:
        points.append("Explain gaps honestly: " + " ".join(gaps[:2]))
    points.append(
        "Credit usage plan: list concrete maintenance tasks such as test generation, issue reproduction, documentation improvements, security review, migration work, or release automation."
    )
    return points


def snapshot_score_hint(rating: str) -> str:
    return {
        "strong": "has substantial public evidence",
        "promising": "has useful evidence with fixable gaps",
        "early": "needs clearer usage or maintenance evidence",
        "needs_evidence": "needs stronger public evidence before applying",
    }.get(rating, "requires manual review")
