# Changelog

All notable changes to **AgentOps OS** will be documented in this file.
This project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html) and [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [1.1.0] - 2027-01-01

### Added
- **One-command project bootstrap & legacy refactor (`scripts/bootstrap_project.py` + `agentops-init` skill)**: Enforces **Coordinator first, sole track creator** across both greenfield (`init`) and legacy (`refactor`) projects, plus deduplicated Coordinator-only track creation (`spawn`). Integrates natively with Antigravity `ConversationService` (zero `DeleteConversation` calls; reversible archive only) and falls back cleanly to `.local/bootstrap-prompts/` starter and calibration cards on Claude Code, Codex, Cursor, Gemini CLI, and Universal clients.
- **Bilingual project lifecycle guides**: Added `docs/PROJECT_LIFECYCLE.md` and `docs/PROJECT_LIFECYCLE.zh-CN.md`, plus `EVO-026` in `evolution-log.md`.
- **User self-sovereign evolution engine**: Every adopter can now evolve personal rules locally without waiting on upstream updates via `~/.agent-ops-os/profile.json`, `local-rules/personal-rules.md`, and `local-rules/evolution-local.md` (strictly preserved across `install update`).
- **Cross-platform weekly scheduler generator (`scripts/setup_evolution.py`)**: Generates local-only weekly evolution jobs for Antigravity, Windows Task Scheduler, macOS `launchd`, and Linux `cron` (with `--dry-run` preview and opt-in `--apply`).
- **Upgraded `scripts/mine_evolution.py`**: Added `--init-profile`, `--profile`, `--only-extra`, built-in `personal_habit` signal category, custom regex/redaction/log-path support via `profile.json`, and copy-paste personal overlay draft blocks.
- **Installer integration (`install.sh` & `install.ps1`)**: Automatically initializes your personal profile non-destructively and adds `--with-evolution` / `-WithEvolution` flags (`--evolution-client`, `--tz`).
- **Bilingual self-evolution guides**: Added `docs/SELF_EVOLUTION.md` and `docs/SELF_EVOLUTION.zh-CN.md`, plus `EVO-025` in `evolution-log.md`.
- **Visual cover & redesigned bilingual READMEs**: Added `assets/hero-banner.png` (`1280x640`), Dual-Track Self-Evolution Mermaid diagram, `<details>` deep-dive sections, and expanded `scripts/validate.py` checks (`<img>` relative links, PNG dimensions, bilingual docs parity).

### Changed
- Bumped compiled Antigravity plugin version metadata to `1.1.0` across `adapters/antigravity/` and `adapters/antigravity-zh/`.
- Updated `.github/workflows/ci.yml` description and validator output to reflect all 9 validation gates.

## [1.0.0] - 2027-01-01

### Added
- **Single-source bilingual core (`core/en` & `core/zh`)**: 1:1 mirrored operating axioms (`core-os.md`), 9-file `playbook/` (`SKILL.md`, chapters `01`-`07`, and sanitized `evolution-log.md` seeded with `EVO-001` through `EVO-024`), and 13 focused operational modules (`modules/*.md`).
- **6-client adapter compiler (`scripts/build_adapters.py`)**: Compiles one clean source into ready-to-use bundles for Antigravity (native Plugin), Claude Code, OpenAI Codex CLI, Cursor, Gemini CLI, and Universal (`AGENTS.md` / Windsurf / Copilot / OpenCode / Cline).
- **7-gate validator (`scripts/validate.py`)**: Enforces zero-leak privacy scanning, broken relative-link checks, 1:1 bilingual parity, always-on byte-budget caps (`< 12,000 B` per compiled core file), Antigravity `plugin.json` schema allowlist, symbol hygiene, and clean Git commit author checks.
- **Cross-project evolution miner (`scripts/mine_evolution.py`)**: Incrementally scans local Antigravity, Claude Code, and Codex session logs with automatic redaction and outputs private weekly evolution candidate reports outside the repo.
- **Cross-platform one-line installers (`install.sh` & `install.ps1`)**: Install globally or per-project and run `update` without overwriting private project rules or `evolution-local.md`.
- **Layer D & private starter templates (`templates/`)**: Clean templates for `AGENTS.md`, `DESIGN.md`, `.local/control-tower.md`, local-only cloud safety rules, and private evolution logs.
- **GitHub Actions CI & Release automation**: Automated validation on every push/PR and automated GitHub Release generation when pushing `v*.*.*` tags.
