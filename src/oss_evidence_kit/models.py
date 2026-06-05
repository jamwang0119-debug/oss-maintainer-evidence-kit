from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any


@dataclass(frozen=True)
class RepoRef:
    owner: str
    name: str

    @property
    def slug(self) -> str:
        return f"{self.owner}/{self.name}"

    @property
    def html_url(self) -> str:
        return f"https://github.com/{self.slug}"


@dataclass
class RepoSnapshot:
    ref: RepoRef
    description: str | None = None
    stars: int = 0
    forks: int = 0
    watchers: int = 0
    open_issues: int = 0
    default_branch: str | None = None
    primary_language: str | None = None
    license_name: str | None = None
    topics: list[str] = field(default_factory=list)
    archived: bool = False
    disabled: bool = False
    private: bool = False
    created_at: str | None = None
    updated_at: str | None = None
    pushed_at: str | None = None
    homepage: str | None = None
    contributors: int = 0
    recent_commits: int = 0
    recent_releases: int = 0
    sampled_open_prs: int = 0
    sampled_closed_prs: int = 0
    sampled_open_issues: int = 0
    sampled_closed_issues: int = 0
    fetched_at: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )
    warnings: list[str] = field(default_factory=list)
    raw_urls: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class ScoreItem:
    name: str
    points: int
    max_points: int
    evidence: str


@dataclass
class EvidenceReport:
    snapshot: RepoSnapshot
    score: int
    rating: str
    score_items: list[ScoreItem]
    strengths: list[str]
    gaps: list[str]
    suggested_application_points: list[str]
    generated_at: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )


def parse_iso_datetime(value: str | None) -> datetime | None:
    if not value:
        return None
    normalized = value.replace("Z", "+00:00")
    try:
        parsed = datetime.fromisoformat(normalized)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        return parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def to_plain_data(value: Any) -> Any:
    if hasattr(value, "__dataclass_fields__"):
        return {
            key: to_plain_data(getattr(value, key))
            for key in value.__dataclass_fields__
        }
    if isinstance(value, list):
        return [to_plain_data(item) for item in value]
    if isinstance(value, dict):
        return {key: to_plain_data(item) for key, item in value.items()}
    return value
