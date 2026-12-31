# Changelog

All notable changes to **AgentOps OS** will be documented in this file.
This project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html) and [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [1.0.0] - 2027-01-01

### Added
- **Single-source bilingual core (`core/en` & `core/zh`)**: 1:1 mirrored operating axioms (`core-os.md`), 9-file `playbook/` (`SKILL.md`, chapters `01`-`07`, and sanitized `evolution-log.md` seeded with `EVO-001` through `EVO-024`), and 13 focused operational modules (`modules/*.md`).
- **6-client adapter compiler (`scripts/build_adapters.py`)**: Compiles one clean source into ready-to-use bundles for Antigravity (native Plugin), Claude Code, OpenAI Codex CLI, Cursor, Gemini CLI, and Universal (`AGENTS.md` / Windsurf / Copilot / OpenCode / Cline).
- **7-gate validator (`scripts/validate.py`)**: Enforces zero-leak privacy scanning, broken relative-link checks, 1:1 bilingual parity, always-on byte-budget caps (`< 12,000 B` per compiled core file), Antigravity `plugin.json` schema allowlist, symbol hygiene, and clean Git commit author checks.
- **Cross-project evolution miner (`scripts/mine_evolution.py`)**: Incrementally scans local Antigravity, Claude Code, and Codex session logs with automatic redaction and outputs private weekly evolution candidate reports outside the repo.
- **Cross-platform one-line installers (`install.sh` & `install.ps1`)**: Install globally or per-project and run `update` without overwriting private project rules or `evolution-local.md`.
- **Layer D & private starter templates (`templates/`)**: Clean templates for `AGENTS.md`, `DESIGN.md`, `.local/control-tower.md`, local-only cloud safety rules, and private evolution logs.
- **GitHub Actions CI & Release automation**: Automated validation on every push/PR and automated GitHub Release generation when pushing `v*.*.*` tags.
