# Changelog

All notable changes to **AgentOps OS** will be documented in this file.
This project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html) and [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [2.0.3] - 2027-01-02

### Changed
- **Controlled historical backfill after mislabeling/wrong-status bug fixes (`core-os.md` §3, `pre-change-deep-audit.md` §4, Playbook Gate 10, `EVO-042`)**: Require a guarded single-transaction backfill (exact row-count assertion + audit entry + derived-state/cache refresh) whenever correcting stored historical labels is safe for user rights, real accounting, and objective facts, preventing future developers and audits from re-triaging resolved noise as open bugs. Real amounts, balance movements, and genuine failure records remain strictly immutable.

## [2.0.2] - 2027-01-01

### Changed
- **Plain-language reporting & zero-guesswork decisions (`core-os.md` §1, `EVO-041`)**: Promoted a bilingual hard rule requiring user-facing summaries and approval questions to lead with plain business language (keeping table/column names, file/line paths, SQL jargon, Git SHAs, and internal ticket IDs inside cross-track tickets and the trailing delivery checklist) and state all 4 key decision facts upfront (what changes with before/after numbers, what stays untouched, sender/recipients/trigger/effective time/how to change later, and approve vs skip outcomes).

## [2.0.1] - 2027-01-01

### Changed
- **Delete deprecated schedules cleanly instead of leaving disabled clutter**: Updated `core/{en,zh}/modules/role-mastery.md`, `core/{en,zh}/playbook/references/08-role-mastery-and-growth-flywheel.md`, `scripts/bootstrap_project.py` Kill Log headings, `scripts/setup_evolution.py` mid-week audit prompts, and `docs/{,zh/}guide/role-mastery.md` to require deleting deprecated, superseded, or long-term zero-spend scheduled automations cleanly (optionally archiving configs under `.local/archive/`) instead of leaving them disabled as dashboard clutter.

## [2.0.0] - 2027-01-01

### Added
- **Portable Tier-1 Role Mastery (`role-mastery` module + playbook `08`)**: Added bilingual `core/{en,zh}/modules/role-mastery.md` and `core/{en,zh}/playbook/references/08-role-mastery-and-growth-flywheel.md` defining a two-layer anti-copy-paste architecture (portable 7-stage expert cognitive loop + per-project `.local/roles/<role>-os.md`), Evidence Cards, 60/20/20 portfolio execution, 6-dimension failure autopsy, and domain-agnostic mastery rubrics for all 9 roles (including data-first SEO and 4-stage GEO verification).
- **MECE Single-Owner Law & automatic overlap checks**: `agentops init`, `refactor`, and `spawn` now emit per-role `.local/roles/<role>-os.md` operating cards with explicit `owned_domains`, `owned_assets`, `last_reviewed`, and Kill-List sections. `agentops doctor` now enforces `control-tower.md <= 15 KB`, zero MECE domain/asset overlap across role cards, `<= 14d` rolling-plan freshness, and zero DAG schedule inversions.
- **Coordinator single-track deep audit (`agentops audit-track`)**: Added 6-dimension per-track audit command checking role-card completeness, freshness, MECE exclusivity, handoff/relay hygiene, signal presence, and DAG alignment, with optional `--emit-ticket` issuing `COURSE_CORRECTION` tickets into `.local/bus/`.
- **4-Wave DAG operating cadence generator (`agentops schedule --mode project-waves`)**: Generates strictly ordered Wave 1 (Raw Signals) -> Wave 2 (Customer Truth) -> Wave 3 (Growth & Build) -> Wave 4 (Coordinator Review) schedules with `balanced` (default) and `daily` presets plus `.local/schedules/wave-plan.json` for automated inversion checks.
- **Dual-loop evolution mining (`scripts/mine_evolution.py`)**: Extended offline mining with offensive and governance categories (`growth_win`, `strategy_cull`, `role_drift`) alongside defensive safety patterns, split cleanly inside generated reports.
- **Bilingual v2.0 documentation**: Added `docs/guide/role-mastery.md` and `docs/zh/guide/role-mastery.md`, updated CLI reference, navigation, and contract/unit test coverage.

## [1.3.7] - 2027-01-01

### Added
- **`agentops show` for `.gitignore`-aware clients**: Added read-only `show --id <id> [--json]` to `scripts/ticket_bus.py` and `scripts/agentops.py` (plus bilingual `agentops-bus` skill docs and `docs/{,zh/}reference/cli.md`) so clients whose built-in `read_file` skips gitignored `.local/` (such as Gemini CLI) can inspect tickets cleanly.
- **Temp-directory workspace-isolation guard in `ticket_bus.py`**: Added `_is_under_temp_dir()` so child CLI sessions running in system temp directories never inherit parent `ANTIGRAVITY_CONVERSATION_ID` or trigger live native `agentapi` pushes unless `AGENT_OPS_OS_AGENTAPI` override is explicitly set.

### Fixed
- **Broken fence & compiled skill link labels**: Removed stray triple-backtick fence and duplicate closing line in `core/zh/modules/agentops-init.md`, and normalized compiled link labels in `scripts/build_adapters.py` (`[agentops-init]`, `[agentops-bus]`, `[project-ops-playbook]`) so models stop echoing `.md` filenames.

### Verified
- **Tier 1 live blank-repo E2E (`docs/{,zh/}reference/testing.md`)**: Upgraded OpenAI Codex CLI (`0.180.0`) and Gemini CLI (`0.74.1`) to full `--scope global` blank-repo verification covering skill discovery, offline `init`/`doctor`, cross-session ticket state transitions (`OPEN -> DONE -> CLOSED`, `0 open`), temp-dir push isolation, zero `.md` suffix echoes, and lossless uninstall (`15/15` automated tests passing).

## [1.3.6] - 2027-01-01

### Added
- **`agentops relay` & `pending_relay` tracking (`EVO-040`)**: Added `relay` subcommand to `scripts/ticket_bus.py` and `scripts/agentops.py` to re-push tickets that were persisted locally when isolated scheduled automations hit cross-project `PermissionDenied`. Automatically refreshes `from_conv_id` and `to_conv_id` from `.local/control-tower.md` roster by default and surfaces `pending_relay` inside `agentops status`.

### Fixed
- **Roster-first `from_conv_id` resolution**: Updated `cmd_send` and ad-hoc `cmd_reply` inside `scripts/ticket_bus.py` to resolve known role IDs from `.local/control-tower.md` before falling back to `ANTIGRAVITY_CONVERSATION_ID`, preventing isolated scheduled automations from stamping unreachable return addresses onto main-workspace tickets.

## [1.3.5] - 2027-01-01

### Added
- **Capture & recording secret hygiene (`EVO-038`)**: Extended zero-leak policy in `core/{en,zh}/playbook/references/05-deploy-ops-security-and-hygiene.md` to explicitly cover screenshots, screen recordings, and demo videos, requiring teams to mask or omit hidden/internal sensitive operations before recording.
- **Save-and-reopen persistence QA (`EVO-039`)**: Added end-to-end round-trip persistence verification (`real input -> save -> reopen/reload -> assert persisted state`) and full fix-and-retest gating to `core/{en,zh}/playbook/references/04-ui-ux-and-visual-acceptance.md`.

## [1.3.4] - 2027-01-01

### Fixed
- **False `[WARN]` in `agentops doctor` after managed-block installs**: Stripped `<!-- agent-ops-os:start --> ... <!-- agent-ops-os:end -->` managed blocks from `AGENTS.md` before checking unmanaged size and pasted global OS section headers inside `scripts/bootstrap_project.py` (`detect_rule_conflicts()`), so installing Codex/Cursor/Universal blocks no longer falsely triggers `no duplicated global OS`.
- **Windows `agentops.cmd` exit-code propagation**: Replaced parenthesized `&& (...)` blocks inside `scripts/install_helper.py` with flat `goto` labels and explicit `exit /b %errorlevel%` so non-zero CLI exit codes propagate reliably on Windows `cmd.exe` and `pwsh`.
- **3-OS CI E2E hardening (`.github/workflows/ci.yml`)**: Committed the scratch repo before asserting `agentops doctor` exits `0`, asserted non-zero exit propagation on `unknown-cmd`, and added explicit `$LASTEXITCODE` checks on Windows steps.

## [1.3.3] - 2027-01-01

### Added
- **`agentops verify` (`scripts/verify_install.py`)**: Post-install verifier checking required paths, balanced single managed marker blocks, `< 12 KB` core budgets, Antigravity `plugin.json` allowlist, Cursor `.mdc` `alwaysApply`/`description` frontmatter, `SKILL.md` frontmatter, bundled script `py_compile`, and live resolution of every relative Markdown link across all 9 clients.
- **9-client official contract compliance suite (`tests/test_client_contracts.py`)**: Exercises all 9 clients across both `global` and `project` scopes in `en` and `zh`, verifies idempotent updates, injects negative faults (missing `alwaysApply`, broken links, duplicate markers), and confirms lossless uninstall preserves user files.
- **3-OS CI matrix + real installer E2E (`.github/workflows/ci.yml`)**: Expanded CI to `ubuntu-latest`, `macos-latest`, and `windows-latest`, running real `sh install.sh` and `pwsh ./install.ps1` clone, global/project install, generated `agentops`/`agentops.cmd` lifecycle, `update`, lossless `uninstall`, and `--purge`.
- **Honest bilingual Testing & Verification Matrix (`docs/reference/testing.md`, `docs/zh/reference/testing.md`)**: Clearly separates Tier 1 (Live Runtime Verified: Antigravity), Tier 2 (3-OS CI Real Installer & Contract Verified: all 9 clients), and Tier 3 (2-Minute Live Client Smoke Protocol for the other 8 tools).
- **Optional `--day daily` cadence (`scripts/setup_evolution.py`)**: Keeps weekly (`--day sun`) as the default for adopters while adding daily scheduling across Antigravity, Windows Task Scheduler, macOS `launchd`, and Linux `cron`.
- **`validate.py --run-tests` & installer flags**: Added `--run-tests` to `scripts/validate.py`, `--source-repo` to `install.sh`, and `AGENT_OPS_OS_REPO` override to `install.ps1`.

### Fixed
- **Installed relative link bug across project-scope & Cursor/Universal installs (`EVO-037`)**: Aligned compiled Cursor and Universal skill trees to `.agents/skills/` inside `scripts/build_adapters.py`, rewrote project-scope links for Claude (`.claude/skills/`), Codex (`.agents/skills/`), and Gemini (`.agents/skills/`) inside `scripts/install_helper.py`, and hardened Windows `agentops.cmd` launcher with `python` / `py -3` fallback and exit-code propagation.

## [1.3.2] - 2027-01-01

### Added
- **Hard auto-push contract (`EVO-036`)**: Upgraded `core/{en,zh}/core-os.md` and `copyable-prompts-codeblock.md` so same-project Antigravity handovers and receipts MUST use `agentops send`/`reply` directly (manual copy-paste codeblocks strictly fallback-only when push fails, cross-IDE, or external copy).
- **Multiline UTF-8 & ad-hoc receipt ergonomics**: Updated bilingual `agentops-bus` modules, guides, and CLI reference with `--body-file`, `--summary-file`, safe slug IDs, and ad-hoc `reply --from --to` (plus `status` scanning all `*.json`).
- **Workspace isolation guard docs & `install.ps1 -AddToPath` (`EVO-035`)**: Documented `--offline` / `--force-live` guards preventing scripts or tests from mutating live sidebar titles, and added opt-in `-AddToPath` to `install.ps1` for persisting `%USERPROFILE%\.agent-ops-os\bin` in User `PATH`.

### Fixed
- Synced `EVO-035` and `EVO-036` into bilingual `evolution-log.md` and updated playbook counts across READMEs and architecture reference.

## [1.3.1] - 2027-01-01

### Added
- **GetAPI.PRO brand identity**: Added official Monolith Portal mark (`assets/brand-mark.svg`), hero attribution line and `Built by GetAPI.PRO` badge across `README.md`, `README.zh-CN.md`, and docs home pages, plus structured footer links (`GetAPI.PRO`, `Models`, `API Docs`, `GitHub`) with clean UTM-free URLs strictly allowlisted in `scripts/validate.py`.

### Fixed
- **Cross-OS LF line endings (`.gitattributes`)**: Eliminated `windows-latest` CI `10. Adapter Drift` failures caused by Windows `core.autocrlf=true` checkout conversion.

## [1.3.0] - 2027-01-01

### Added
- **Unified `agentops` CLI (`scripts/agentops.py`)**: Single command entry (`init`, `refactor`, `spawn`, `doctor`, `send`, `transition`, `reply`, `close`, `status`, `evolve`, `schedule`, `update`, `uninstall`, `--version`) auto-installed to `~/.agent-ops-os/bin/agentops` and `agentops.cmd` by `install_helper.py` so every documented command works from any directory.
- **Full bilingual MkDocs Material docs site (`docs/`, `mkdocs.yml`, `.github/workflows/docs.yml`)**: Structured, searchable EN/ZH guides & CLI reference deployed automatically to GitHub Pages (`https://zhongweiv.github.io/agent-ops-os/`).
- **Permanent cross-platform test suite (`tests/test_agent_ops_os.py`) & dual-OS CI matrix**: Automated `unittest` coverage running on both `ubuntu-latest` and `windows-latest` (CLI routing, 6 project types + monorepo detection, HTTP `ConversationService` stub with zero `DeleteConversation`, doctor conflict detection, ticket state machine & 5-column ledger isolation, 9-client install/uninstall/`--purge`, streaming miner, and 4-platform schedulers).
- **Custom blueprint architecture diagram (`assets/architecture-overview.png`)**: Full-bleed `1280x720` visual paired with redesigned, calmer, scannable `README.md` and `README.zh-CN.md`.

### Fixed
- **Direct native `agentapi` push in `scripts/ticket_bus.py`**: Prioritizes `ANTIGRAVITY_AGENTAPI_EXE` over Windows `.bat` wrappers for lossless UTF-8 delivery and real-time target wake-up (verified live).
- **Dynamic semantic control-tower sync**: `sync_control_tower_row` now locates the real ledger section semantically and matches exact table column counts (5-column or 6-column) without ever touching unrelated sections.
- **Custom ticket IDs**: Supports `REQ-A31` / `REQ-D23` alphanumeric ticket IDs alongside auto-incrementing numeric `REQ-XX`.
- **Monorepo & nested Git detection in `scripts/bootstrap_project.py`**: Scans one level down when root lacks markers so multi-repo workspaces detect accurate app type, stack, and nested Git repos without false warnings.
- **Stronger `doctor` conflict checks**: Adds detection for zero-downtime vs container-recreate conflicts and unsafe force-push allowances.

## [1.2.0] - 2027-01-01

### Added
- **Zero-copy cross-track ticket bus (`scripts/ticket_bus.py` + `agentops-bus` module)**: Persisted local ticket state machine under `.local/bus/REQ-XX.json` (`OPEN -> AUDITED -> APPROVED -> DONE -> VERIFIED -> CLOSED` / `BLOCKED`) with automatic Antigravity `agentapi send-message` push delivery, control-tower ledger syncing, deterministic `status --open-only --stale-hours`, and 1-line cross-IDE fallback.
- **4-zone physical rule isolation & conflict detection (`EVO-034`)**: Clear separation across Zone 1 (upstream OS), Zone 2 (`~/.agent-ops-os/local-rules/`), Zone 3 (`<project>/.agentops/rules/project-rules.md` + thin `AGENTS.md`), and Zone 4 (`<project>/.local/`), plus `templates/project-rules.template.md` and automated conflict/bloat/untracked-`.local/` checks inside `bootstrap_project.py doctor`.
- **All-project-type presets & auto-detection**: `bootstrap_project.py` now auto-detects `web`, `mobile`, `desktop`, `game`, `backend`, and `cli` repos and supports `--preset minimal|engineering|full-ops` with tailored verification bars.
- **Lossless managed-block multi-client installer & uninstaller (`scripts/install_helper.py`)**: Wires rules cleanly into Antigravity, Claude Code (`@` import in `CLAUDE.md`), OpenAI Codex CLI (`AGENTS.md`), Gemini CLI (`GEMINI.md`), Cursor (`agentops-*.mdc`), Windsurf, GitHub Copilot, Cline (`.clinerules/agent-ops-os.md`), and OpenCode without overwriting existing rules; adds `uninstall` (`--purge` / `-Purge` optional) stripping only managed blocks and allowlisted skill directories.
- **7 distilled cross-project lessons (`EVO-027` - `EVO-033`)**: Recurring-job `--reuse-conversation`, server-first client fan-out checklists, 3-way `main` alignment & asset hygiene, dead-code removal vs reversible chat archiving, daily experiment stop-loss gates, full-state UI sweep & local-first media QA, and logged-in pass completion.
- **Production Origin attribution**: Added tasteful clean-URL attribution to [GetAPI.pro](https://getapi.pro) in `README.md` / `README.zh-CN.md` (with zero-leak privacy gate remaining locked everywhere else).

### Fixed
- **Streaming `mine_evolution.py`**: Switched to line-by-line streaming with a bounded 32 MB tail window, fixed nested Codex `payload.role == "user"` extraction, parsed Antigravity `<USER_REQUEST>` envelopes, and filtered initialization template noise.
- **Self-contained skill scripts**: `build_adapters.py` now bundles `bootstrap_project.py` and `ticket_bus.py` directly inside `skills/*/scripts/` so `--scope project` installs work standalone in cloned repos.

### Changed
- Expanded `scripts/validate.py` to 10 gates (added `py_compile` verification across repo & bundled scripts plus duplicate module-name conflict checks) and bumped compiled adapters to `1.2.0`.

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
