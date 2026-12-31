# Contributing to AgentOps OS

Thank you for helping improve AgentOps OS! This repository is designed around **one clean source compiling to six AI coding clients**, plus strict privacy and context-budget discipline.

## Where a New Rule Belongs (4-Layer Taxonomy)

Before adding a rule, check for duplicates in `core/` and `evolution-log.md`:

1. **Layer A (`core/{en,zh}/core-os.md`)**: Universal 1-2 sentence axioms needed on almost every turn. Keep compiled always-on files strictly under `12,000` bytes.
2. **Layer B (`core/{en,zh}/playbook/`)**: Cross-project workflows, checklists, and anonymized lessons (`EVO-XXX`).
3. **Layer C (`core/{en,zh}/modules/`)**: Single-topic conditional rules triggered by specific tasks (deployments, audits, content, visual QA, browser tooling). Never add a second near-duplicate file for the same topic.
4. **Layer D (your own repo)**: Project-specific brand names, pricing, domains, servers, cloud account IDs, or secrets. These never belong in this public repo.

## Bilingual Parity & Privacy Rules

- Every edit to `core/en/` must have a matching update in `core/zh/` (and vice versa).
- Never include personal emails, local user paths, machine names, private domains, internal server IPs, API keys, tokens, or private repository hashes.
- Use relative Markdown links inside `core/` and `templates/` so links work on Windows, macOS, and Linux.
- Avoid Unicode arrow characters in rules and documentation; use plain ASCII `->` when indicating flow.

## Pull Request Checklist

1. Edit source files under `core/en/`, `core/zh/`, `templates/`, or `scripts/` (never hand-edit generated files under `adapters/`).
2. Rebuild adapters:
   ```sh
   python scripts/build_adapters.py
   ```
3. Run the 7-gate validator:
   ```sh
   python scripts/validate.py --check-adapters
   ```
4. Confirm all checks pass before opening a pull request.
