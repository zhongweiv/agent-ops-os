# Security & Privacy Policy

AgentOps OS contains Markdown operating rules, templates, and zero-dependency Python tooling. Security and privacy are enforced at both commit time and CI time.

## Guarantees

- **Zero secrets & zero telemetry**: None of the scripts (`build_adapters.py`, `validate.py`, `mine_evolution.py`, `install.sh`, `install.ps1`) send telemetry or upload logs anywhere.
- **Local-only log mining**: `scripts/mine_evolution.py` runs strictly offline on your own machine, stores its incremental cursor under `~/.agent-ops-os/`, and redacts emails, URLs, tokens, IP addresses, and home paths before writing candidate reports.
- **Automated release gate**: Every push, pull request, and automated patch evolution run must pass `python scripts/validate.py --check-adapters` (including strict privacy, credential, path, and author checks). If any check flags a potential leak, publishing halts immediately for manual review.

## Reporting a Vulnerability or Sensitive Data

If you spot a bug, script security issue, or any accidentally leaked identifier, please do not post sensitive details publicly. Report it privately through **GitHub Security Advisories** (Repository `Security` tab -> `Report a vulnerability`).

- Maintainer response target: within 48 hours.
- Confirmed leaks are scrubbed and patched immediately with a new release tag.
