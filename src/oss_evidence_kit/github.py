from __future__ import annotations

import json
import os
import re
import ssl
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from typing import Any

import certifi

from .models import RepoRef, RepoSnapshot

GITHUB_API = "https://api.github.com"


class GitHubError(RuntimeError):
    pass


def parse_repo_ref(value: str) -> RepoRef:
    candidate = value.strip()
    if not candidate:
        raise ValueError("repository value is empty")

    if candidate.startswith("git@github.com:"):
        candidate = candidate.removeprefix("git@github.com:").removesuffix(".git")
        return _parse_slug(candidate)

    if "://" not in candidate and re.match(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$", candidate):
        return _parse_slug(candidate)

    parsed = urllib.parse.urlparse(candidate)
    host = parsed.netloc.lower()
    if host not in {"github.com", "www.github.com"}:
        raise ValueError("only GitHub repository URLs are supported")
    parts = [part for part in parsed.path.strip("/").split("/") if part]
    if len(parts) < 2:
        raise ValueError("GitHub URL must include owner and repository")
    return _parse_slug("/".join(parts[:2]).removesuffix(".git"))


def _parse_slug(slug: str) -> RepoRef:
    parts = slug.strip("/").split("/")
    if len(parts) != 2 or not all(parts):
        raise ValueError("repository must look like owner/repo")
    return RepoRef(owner=parts[0], name=parts[1])


@dataclass
class GitHubClient:
    token: str | None = None
    timeout: int = 20

    @classmethod
    def from_env(cls) -> "GitHubClient":
        return cls(token=os.getenv("GITHUB_TOKEN"))

    def snapshot(self, ref: RepoRef) -> RepoSnapshot:
        repo = self._get(f"/repos/{ref.slug}")
        contributors = self._get_evidence_list(f"/repos/{ref.slug}/contributors?per_page=100")
        commits = self._get_evidence_list(f"/repos/{ref.slug}/commits?per_page=100")
        releases = self._get_evidence_list(f"/repos/{ref.slug}/releases?per_page=20")
        pulls = self._get_evidence_list(f"/repos/{ref.slug}/pulls?state=all&per_page=100")
        issues = self._get_evidence_list(f"/repos/{ref.slug}/issues?state=all&per_page=100")

        license_info = repo.get("license") or {}
        issue_items = [item for item in issues if "pull_request" not in item]
        snapshot = RepoSnapshot(
            ref=ref,
            description=repo.get("description"),
            stars=int(repo.get("stargazers_count") or 0),
            forks=int(repo.get("forks_count") or 0),
            watchers=int(repo.get("subscribers_count") or repo.get("watchers_count") or 0),
            open_issues=int(repo.get("open_issues_count") or 0),
            default_branch=repo.get("default_branch"),
            primary_language=repo.get("language"),
            license_name=license_info.get("spdx_id") or license_info.get("name"),
            topics=list(repo.get("topics") or []),
            archived=bool(repo.get("archived")),
            disabled=bool(repo.get("disabled")),
            private=bool(repo.get("private")),
            created_at=repo.get("created_at"),
            updated_at=repo.get("updated_at"),
            pushed_at=repo.get("pushed_at"),
            homepage=repo.get("homepage"),
            contributors=len(contributors),
            recent_commits=len(commits),
            recent_releases=len(releases),
            sampled_open_prs=sum(1 for item in pulls if item.get("state") == "open"),
            sampled_closed_prs=sum(1 for item in pulls if item.get("state") == "closed"),
            sampled_open_issues=sum(1 for item in issue_items if item.get("state") == "open"),
            sampled_closed_issues=sum(1 for item in issue_items if item.get("state") == "closed"),
            raw_urls={
                "repository": repo.get("html_url") or ref.html_url,
                "api": f"{GITHUB_API}/repos/{ref.slug}",
                "contributors": f"{GITHUB_API}/repos/{ref.slug}/contributors",
                "commits": f"{GITHUB_API}/repos/{ref.slug}/commits",
                "releases": f"{GITHUB_API}/repos/{ref.slug}/releases",
                "pulls": f"{GITHUB_API}/repos/{ref.slug}/pulls",
                "issues": f"{GITHUB_API}/repos/{ref.slug}/issues",
            },
        )

        if len(commits) == 100:
            snapshot.warnings.append("Commit count is capped at the first 100 API results.")
        if len(pulls) == 100:
            snapshot.warnings.append("Pull request count is capped at the first 100 API results.")
        if len(issues) == 100:
            snapshot.warnings.append("Issue count is capped at the first 100 API results.")
        return snapshot

    def _get_evidence_list(self, path: str) -> list[dict[str, Any]]:
        source = path.split("?", 1)[0].rsplit("/", 1)[-1]
        try:
            data = self._get(path)
        except GitHubError:
            raise GitHubError(
                f"Cannot verify {source}; no evidence pack was generated. "
                "Check GitHub availability and rate limits, then retry."
            ) from None
        if not isinstance(data, list) or any(not isinstance(item, dict) for item in data):
            raise GitHubError(
                f"Unexpected GitHub response for {source}; no evidence pack was generated."
            )
        return data

    def _get(self, path: str) -> Any:
        url = path if path.startswith("http") else f"{GITHUB_API}{path}"
        request = urllib.request.Request(url)
        request.add_header("Accept", "application/vnd.github+json")
        request.add_header("X-GitHub-Api-Version", "2022-11-28")
        request.add_header("User-Agent", "oss-maintainer-evidence-kit")
        if self.token:
            request.add_header("Authorization", f"Bearer {self.token}")

        try:
            context = ssl.create_default_context(cafile=certifi.where())
            with urllib.request.urlopen(request, timeout=self.timeout, context=context) as response:
                return json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")
            raise GitHubError(f"GitHub API request failed: {exc.code} {body}") from exc
        except urllib.error.URLError as exc:
            raise GitHubError(f"GitHub API request failed: {exc.reason}") from exc
        except json.JSONDecodeError as exc:
            raise GitHubError("GitHub API returned invalid JSON") from exc
