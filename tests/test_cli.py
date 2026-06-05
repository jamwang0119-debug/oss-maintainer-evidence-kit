import json

from oss_evidence_kit.cli import main


def test_cli_generates_pack_from_json(tmp_path):
    fixture = tmp_path / "snapshot.json"
    fixture.write_text(
        json.dumps(
            {
                "ref": {"owner": "example", "name": "project"},
                "description": "Useful OSS project",
                "stars": 42,
                "forks": 7,
                "watchers": 3,
                "license_name": "MIT",
                "pushed_at": "2026-05-20T00:00:00Z",
                "contributors": 2,
                "recent_commits": 10,
                "sampled_closed_prs": 3,
                "sampled_closed_issues": 2,
            }
        ),
        encoding="utf-8",
    )
    out_dir = tmp_path / "pack"

    exit_code = main(["example/project", "--from-json", str(fixture), "--out", str(out_dir)])

    assert exit_code == 0
    assert (out_dir / "repo-health.md").exists()
    assert (out_dir / "application-brief.md").exists()
    assert (out_dir / "evidence.json").exists()
