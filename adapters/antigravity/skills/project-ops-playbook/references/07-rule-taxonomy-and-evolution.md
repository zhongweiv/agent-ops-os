# 07 - 4-Layer Rule Taxonomy, Auto-Evolution Protocol & Project Bootstrap

Solves the four long-term failure modes of growing agent rule sets: rule sprawl, duplicate files, silent context-budget eviction, and lost cross-project lessons.

## 1. 4-Layer Placement Decision Tree

| Layer | Location | Loading Mode | What Belongs Here | Hard Cap |
| --- | --- | --- | --- | --- |
| **Layer A - Core OS** | [core-os.md](../../../rules/AGENTS.md) | `always_on` (every turn) | Universal 1-2 sentence axioms needed across nearly every task | **Total `always_on` strictly `< 16 KB`** (compiled single file `< 12 KB`, zero eviction) |
| **Layer B - Playbook** | [playbook/SKILL.md](../SKILL.md) | Progressive on-demand | Cross-project workflows, 12-gate checklists, architecture/UI/ops/growth guides, anonymized log | No private project IPs, domains, emails, table names, or prices |
| **Layer C - Focused Module** | `core/en/modules/<single-topic>.md` | Conditional (`model_decision` + crisp `description`) | Deep single-topic guides (audit, deploy, paid tests, SEO, mobile, visuals, browser) | **1 topic = 1 file**; merge into existing files instead of adding duplicates |
| **Layer D - Project Rules** | `<repo>/AGENTS.md`, `DESIGN.md`, `.local/control-tower.md`, `evolution-local.md` | Scoped to one repo only | Brand rules, pricing/routing invariants, server aliases, track roster, private lessons | Never leak private cloud rules or secrets into public repos |

### One-Line Routing Rule

1. Specific to **one project** -> **Layer D**.
2. Reusable across projects, needed only in **specific scenarios** -> **Layer C** (merge into existing module).
3. Cross-project **workflow, checklist, or anonymized lesson** -> **Layer B** (`playbook/references/` or [evolution-log.md](./evolution-log.md)).
4. Cross-project **1-line axiom needed on almost every turn** -> **Layer A** (merge into [core-os.md](../../../rules/AGENTS.md), keeping total `always_on < 16 KB`).

## 1.5 4-Zone Directory Isolation & Conflict Precedence Contract

| Zone | Canonical Directory | Owner | Committed to Git? | Precedence |
| --- | --- | --- | --- | --- |
| **Zone 1 - Global Upstream OS** | `~/.agent-ops-os/repo/` (compiled into plugins / managed blocks) | Upstream `AgentOps OS` | No (machine) | **1 (baseline)** universal axioms & safety floor |
| **Zone 2 - Personal Habit Overlay** | `~/.agent-ops-os/local-rules/` (`personal-rules.md`, `evolution-local.md`, `profile.json`) | Individual developer | No (machine) | **2** overrides Zone 1 style/workflow prefs |
| **Zone 3 - Project Team Rules** | `<project>/.agentops/rules/` (`project-rules.md`, etc.) + thin `<project>/AGENTS.md` + `DESIGN.md` | Project team | **Yes** | **3** overrides Zone 1/2 stack/naming/deploy rules |
| **Zone 4 - Local Project Runtime** | `<project>/.local/` (`control-tower.md`, `bus/`, `evolution-local.md`, `overrides.md`) | Local machine | **Never** (gitignored) | **4 (highest)** local aliases/ledger/tickets |

Three anti-conflict laws:
1. **Separate directories**: Upstream updates touch only Zone 1 and managed blocks. Keep `<project>/AGENTS.md` a thin index pointing to `.agentops/rules/` — never paste full global rules into project docs.
2. **Deterministic precedence with locked safety floor**: `Zone 4 > Zone 3 > Zone 2 > Zone 1`. Core safety floors (no secret leaks, confirm destructive/paid/external actions, reversible chat archiving) **cannot be weakened** in any higher zone.
3. **Automated conflict audit**: Run `python ./scripts/bootstrap_project.py doctor --project .` to catch tracked `.local/` files, bloated/duplicated `AGENTS.md`, and conflicting branch/safety directives across Zones 2-4.

## 2. Dual-Track Self-Evolution SOP (Upstream Baseline + Personal Overlay)

1. **5 capture signals**: Explicit user correction/mandate; pattern repeating `>=2` times across conversations; novel prod/policy/cache root cause; tool or API behavior shift; duplicate rule or budget pressure.
2. **Initialize personal evolution profile**: Run `python scripts/mine_evolution.py --init-profile` to create `~/.agent-ops-os/profile.json`, `local-rules/personal-rules.md`, and `local-rules/evolution-local.md` without overwriting existing files. Customize `custom_signal_patterns`, `custom_redactions`, and `extra_log_paths` to match your own habits and private tools.
3. **Weekly cross-project mining**: Run `python scripts/mine_evolution.py` (or configure a local-only schedule via `python scripts/setup_evolution.py --client antigravity|windows-task|macos-launchd|linux-cron`). It incrementally scans local Antigravity, Claude Code, and Codex logs, redacts sensitive data locally, flags patterns seen in `>=2` distinct conversations as `HIGH`, and drafts personal overlay rows under `~/.agent-ops-os/reports/`. See the [Self-Sovereign Evolution Guide](https://github.com/zhongweiv/agent-ops-os/blob/main/docs/SELF_EVOLUTION.md).
4. **Deduplicate & separate tracks**: Keep personal habits and repo-private lessons inside `~/.agent-ops-os/local-rules/` (never touched by upstream `update`). Log generic cross-project rules as `EVO-XXX` in [evolution-log.md](./evolution-log.md).
5. **Promote & validate**: Once confirmed or repeated `>=2` times, merge generic rules into Layer A/B/C and mark `PROMOTED`. Keep `core/en` and `core/zh` in 1:1 parity, run `python scripts/build_adapters.py`, and pass `python scripts/validate.py --check-adapters` before releasing.
6. **Periodic pruning (every 15 entries)**: Merge overlapping entries and confirm `< 16 KB` always-on budget, zero dead links, and zero banned symbols.
7. **Clickable Markdown links**: Whenever creating or editing a rule, playbook, plan, or summary `.md`, link every referenced existing `.md` file directly (excluding cross-project placeholder names).

## 3. 6-Step Project Bootstrap (Greenfield & Legacy)

1. **Run `agentops-init` (`bootstrap_project.py`)**: Following [01-multi-track-org-and-control-tower.md](./01-multi-track-org-and-control-tower.md) Section 5 and [agentops-init.md](../../agentops-init/SKILL.md), run `init` on greenfield projects (establishes & pins `[Coordinator]` first, then spawns & pins `[Dev]`) or `refactor` on legacy projects (read-only audit table, non-destructive append, reversible archive, calibration cards).
2. Ensure `<repo>/AGENTS.md` exists (created from `templates/project-AGENTS.md` on new repos; appended safely on legacy repos).
3. Pass `--with-design` to copy `templates/project-DESIGN.md` to `<repo>/DESIGN.md` for user-facing apps.
4. Confirm `.gitignore` ignores `.local/` and `.local/control-tower.md` records both tracks plus `REQ-01`.
5. Add minimal zero-downtime swap + single-backup scripts and core CI drift tests before first launch.
6. After first ship, close Gates 10-12: live check, real metrics review, and first `.local/evolution-local.md` entry.
