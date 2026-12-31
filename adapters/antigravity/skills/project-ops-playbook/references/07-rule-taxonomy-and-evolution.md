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

## 2. Active Self-Evolution SOP (Real-Time + Weekly Log Mining)

1. **5 capture signals**: Explicit user correction/mandate; pattern repeating `>=2` times across conversations; novel prod/policy/cache root cause; tool or API behavior shift; duplicate rule or budget pressure.
2. **Weekly cross-project mining**: Run `python scripts/mine_evolution.py` to incrementally scan all local Antigravity, Claude Code, and Codex logs. It automatically redacts paths/emails/tokens/IPs and writes a private candidate report to `~/.agent-ops-os/reports/`, flagging patterns seen in `>=2` distinct conversations as `HIGH`.
3. **Deduplicate & log**: Check existing modules and [evolution-log.md](./evolution-log.md) first. Store project-private rules in local `evolution-local.md` (never overwritten by updates); log generic rules as `EVO-XXX`.
4. **Promote & validate**: Once confirmed or repeated `>=2` times, merge into Layer A/B/C and mark `PROMOTED`. Keep `core/en` and `core/zh` in 1:1 parity, run `python scripts/build_adapters.py`, and pass `python scripts/validate.py --check-adapters` before releasing.
5. **Periodic pruning (every 15 entries)**: Merge overlapping entries and confirm `< 16 KB` always-on budget, zero dead links, and zero banned symbols.
6. **Clickable Markdown links**: Whenever creating or editing a rule, playbook, plan, or summary `.md`, link every referenced existing `.md` file directly (excluding cross-project placeholder names).

## 3. 6-Step New Project Bootstrap

1. **Create 2 pinned tracks**: Following [01-multi-track-org-and-control-tower.md](./01-multi-track-org-and-control-tower.md) Section 5, set up and pin `[Coordinator] Global Scheduling & Review` and `[Dev] Code & Releases` with bound project IDs and 6-element starter prompts.
2. Copy `templates/project-AGENTS.md` to `<repo>/AGENTS.md`.
3. Copy `templates/project-DESIGN.md` to `<repo>/DESIGN.md` for user-facing apps.
4. Copy `templates/control-tower.template.md` to `.local/control-tower.md` and record the two track links plus `REQ-01`.
5. Add minimal zero-downtime swap + single-backup scripts and core CI drift tests before first launch.
6. After first ship, close Gates 10-12: live check, real metrics review, and first `evolution-local.md` entry.
