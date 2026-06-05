from __future__ import annotations

import json
from pathlib import Path

from .models import EvidenceReport, to_plain_data


def write_pack(report: EvidenceReport, out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "repo-health.md").write_text(render_repo_health(report), encoding="utf-8")
    (out_dir / "application-brief.md").write_text(render_application_brief(report), encoding="utf-8")
    (out_dir / "evidence.json").write_text(render_json(report), encoding="utf-8")


def render_json(report: EvidenceReport) -> str:
    return json.dumps(to_plain_data(report), indent=2, ensure_ascii=False) + "\n"


def render_repo_health(report: EvidenceReport) -> str:
    snapshot = report.snapshot
    lines = [
        f"# Repository Health: {snapshot.ref.slug}",
        "",
        f"- Repository: {snapshot.raw_urls.get('repository', snapshot.ref.html_url)}",
        f"- Rating: `{report.rating}`",
        f"- Score: `{report.score}/100`",
        f"- Generated at: `{report.generated_at}`",
        "",
        "## Summary",
        "",
        f"- Description: {snapshot.description or 'Not provided'}",
        f"- Language: {snapshot.primary_language or 'Unknown'}",
        f"- License: {snapshot.license_name or 'Not detected'}",
        f"- Stars / forks / watchers: {snapshot.stars:,} / {snapshot.forks:,} / {snapshot.watchers:,}",
        f"- Contributors sampled: {snapshot.contributors:,}",
        f"- Recent commits sampled: {snapshot.recent_commits:,}",
        f"- Releases sampled: {snapshot.recent_releases:,}",
        f"- PRs sampled open / closed: {snapshot.sampled_open_prs:,} / {snapshot.sampled_closed_prs:,}",
        f"- Issues sampled open / closed: {snapshot.sampled_open_issues:,} / {snapshot.sampled_closed_issues:,}",
        "",
        "## Score Breakdown",
        "",
    ]
    for item in report.score_items:
        lines.append(f"- {item.name}: `{item.points}/{item.max_points}` - {item.evidence}")
    lines.extend(["", "## Strengths", ""])
    lines.extend(_bullet_list(report.strengths))
    lines.extend(["", "## Gaps To Review", ""])
    lines.extend(_bullet_list(report.gaps or ["No major public evidence gaps were detected by the default checks."]))
    if snapshot.warnings:
        lines.extend(["", "## Data Warnings", ""])
        lines.extend(_bullet_list(snapshot.warnings))
    lines.extend(["", "## Source URLs", ""])
    for name, url in sorted(snapshot.raw_urls.items()):
        lines.append(f"- {name}: {url}")
    lines.append("")
    return "\n".join(lines)


def render_application_brief(report: EvidenceReport) -> str:
    snapshot = report.snapshot
    lines = [
        f"# Application Brief: {snapshot.ref.slug}",
        "",
        "Use this as a drafting aid. Replace bracketed text with your real maintainer context.",
        "",
        "## Repository",
        "",
        f"- URL: {snapshot.raw_urls.get('repository', snapshot.ref.html_url)}",
        f"- Description: {snapshot.description or '[Add a one-sentence project description]'}",
        f"- Public evidence rating: `{report.rating}` (`{report.score}/100`)",
        "",
        "## Maintainer Role",
        "",
        "I am a [primary/core] maintainer for this repository. My responsibilities include [release management, pull request review, issue triage, documentation, security response, roadmap planning, community support].",
        "",
        "Evidence to cite:",
        "",
    ]
    role_evidence = [
        f"{snapshot.sampled_closed_prs:,} sampled closed pull requests.",
        f"{snapshot.sampled_closed_issues:,} sampled closed issues.",
        f"{snapshot.recent_releases:,} sampled releases.",
        f"{snapshot.contributors:,} sampled contributors.",
    ]
    lines.extend(_bullet_list(role_evidence))
    lines.extend([
        "",
        "## Why This Project Is Eligible",
        "",
    ])
    eligibility = [
        f"{snapshot.stars:,} stars, {snapshot.forks:,} forks, and {snapshot.watchers:,} watchers are visible on GitHub.",
        f"Primary language: {snapshot.primary_language or 'unknown'}.",
        f"License: {snapshot.license_name or 'not detected; resolve this before applying if the project is intended to be open source'}.",
    ]
    if snapshot.topics:
        eligibility.append("Topics: " + ", ".join(snapshot.topics) + ".")
    lines.extend(_bullet_list(eligibility))
    lines.extend(["", "## Suggested Talking Points", ""])
    lines.extend(_bullet_list(report.suggested_application_points))
    lines.extend(["", "## Gaps To Explain Honestly", ""])
    lines.extend(_bullet_list(report.gaps or ["No major gaps were detected by the default public checks."]))
    lines.extend([
        "",
        "## Responsible Support Usage Plan",
        "",
        "If selected, I would use support for:",
        "",
        "- Reproducing and fixing long-standing issues.",
        "- Generating or improving tests around high-risk paths.",
        "- Improving documentation and contributor onboarding.",
        "- Reviewing security-sensitive changes and dependency updates.",
        "- Automating release or maintenance workflows that currently require manual work.",
        "",
    ])
    return "\n".join(lines)


def _bullet_list(items: list[str]) -> list[str]:
    return [f"- {item}" for item in items]
