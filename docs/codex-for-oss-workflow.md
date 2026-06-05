# Codex for OSS Application Workflow

Use this workflow for any maintainer support program that asks for repository
impact, maintenance evidence, or planned use of credits.

## 1. Generate the evidence pack

```bash
oss-evidence-kit https://github.com/owner/repo --out evidence-pack
```

## 2. Review the public evidence

Open `repo-health.md` and check:

- Is the repository active enough to support a maintainer claim?
- Are usage signals public and accurate?
- Are governance signals visible, such as license, releases, or contributors?
- Are risk notes fair and explainable?

## 3. Draft the application

Use `application-brief.md` as a starting point. Replace generic text with your
real maintainer context:

- What parts of the project do you maintain?
- Which responsibilities do you own: releases, reviews, triage, security,
  documentation, roadmap, community support?
- Why does the project matter to users or a larger ecosystem?
- How would support improve project quality or maintainability?

## 4. Avoid weak claims

Do not imply you are a core maintainer if you only opened a few pull requests.
Do not buy stars, hide inactive maintenance, or overstate adoption. A smaller
but honest project is easier to defend than a polished but misleading story.
