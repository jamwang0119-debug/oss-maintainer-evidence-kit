# OSS Maintainer Evidence Kit

Generate a concise evidence pack for an open source repository. The pack helps
maintainers explain project usage, maintenance activity, governance signals, and
application-ready talking points without inflating claims.

This is useful when applying to maintainer support programs such as
[OpenAI Codex for OSS](https://openai.com/form/codex-for-oss/), grant programs,
sponsorship reviews, or internal OSS approval workflows.

## What it creates

- `repo-health.md`: repository activity, governance, and risk summary.
- `application-brief.md`: form-ready notes for maintainer role, project
  eligibility, and responsible credit usage.
- `evidence.json`: machine-readable snapshot and scoring details.

The tool uses public GitHub API data by default. If `GITHUB_TOKEN` is present,
it will use it for a higher rate limit. It never writes to GitHub.

## Quick Start

```bash
python -m pip install -e .
oss-evidence-kit https://github.com/owner/repo --out evidence-pack
```

You can also run it without installation:

```bash
python -m oss_evidence_kit https://github.com/owner/repo --out evidence-pack
```

## Examples

```bash
oss-evidence-kit openai/openai-python --out openai-python-evidence
oss-evidence-kit https://github.com/pallets/flask --out flask-evidence --json
```

## Interpreting the Score

The score is a readiness signal, not an approval prediction.

- `strong`: substantial public evidence for usage, maintenance, and governance.
- `promising`: enough signals to draft a credible application, with gaps to fill.
- `early`: real project signals exist, but impact or maintenance evidence is thin.
- `needs_evidence`: too little public evidence for a strong maintainer claim.

Do not use the output as a substitute for honest maintainer judgment. The best
applications still need accurate context: why the project matters, what you
actually maintain, and how support would improve the project.

## Development

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install -e ".[dev]"
pytest
```

## License

MIT
