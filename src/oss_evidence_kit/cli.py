from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .analyze import analyze_snapshot
from .github import GitHubClient, GitHubError, parse_repo_ref
from .models import RepoRef, RepoSnapshot
from .render import render_json, write_pack


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="oss-evidence-kit",
        description="Generate an evidence pack for an open source GitHub repository.",
    )
    parser.add_argument("repository", help="GitHub repository URL or owner/repo slug")
    parser.add_argument(
        "--out",
        default="evidence-pack",
        help="Output directory for generated files (default: evidence-pack)",
    )
    parser.add_argument(
        "--from-json",
        type=Path,
        help="Load a saved GitHub snapshot JSON instead of fetching live data.",
    )
    parser.add_argument(
        "--token",
        help="GitHub token for higher rate limits. Defaults to GITHUB_TOKEN.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Print the final report JSON to stdout after writing files.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        ref = parse_repo_ref(args.repository)
        snapshot = _load_snapshot(args.from_json, ref) if args.from_json else _fetch_snapshot(ref, args.token)
        report = analyze_snapshot(snapshot)
        output_dir = Path(args.out)
        write_pack(report, output_dir)
    except (ValueError, GitHubError, OSError, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    print(f"Wrote evidence pack to {output_dir}")
    print(f"Rating: {report.rating} ({report.score}/100)")
    if args.json:
        print(render_json(report))
    return 0


def _fetch_snapshot(ref: RepoRef, token: str | None) -> RepoSnapshot:
    client = GitHubClient(token=token) if token else GitHubClient.from_env()
    return client.snapshot(ref)


def _load_snapshot(path: Path, ref: RepoRef) -> RepoSnapshot:
    data = json.loads(path.read_text(encoding="utf-8"))
    snapshot_data = data.get("snapshot", data)
    raw_ref = snapshot_data.get("ref", {})
    snapshot_ref = RepoRef(
        owner=raw_ref.get("owner") or ref.owner,
        name=raw_ref.get("name") or ref.name,
    )
    allowed = {
        field: value
        for field, value in snapshot_data.items()
        if field in RepoSnapshot.__dataclass_fields__ and field != "ref"
    }
    return RepoSnapshot(ref=snapshot_ref, **allowed)


if __name__ == "__main__":
    raise SystemExit(main())
