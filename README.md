<div align="center">
  <img src="./assets/hero-banner.png" alt="AgentOps OS - Self-Evolving Multi-Track Agent OS" width="100%" />
  <h1>AgentOps OS</h1>
  <p><strong>Self-evolving multi-track AI Agent Ops OS for Web, Mobile, Desktop, Game &amp; Backend projects across 9 AI coding tools.</strong></p>
  <p>
    <a href="./README.md">English</a> |
    <a href="./README.zh-CN.md">简体中文</a>
  </p>
  <p>
    <a href="./LICENSE"><img src="https://img.shields.io/badge/License-MIT-0F172A.svg" alt="MIT License" /></a>
    <a href="https://github.com/zhongweiv/agent-ops-os/actions/workflows/ci.yml"><img src="https://github.com/zhongweiv/agent-ops-os/actions/workflows/ci.yml/badge.svg" alt="CI" /></a>
    <a href="https://github.com/zhongweiv/agent-ops-os/releases"><img src="https://img.shields.io/github/v/release/zhongweiv/agent-ops-os?color=38BDF8" alt="Release" /></a>
    <img src="https://img.shields.io/badge/Clients-9%20IDEs%20%26%20CLIs-1E293B.svg" alt="9 IDEs & CLIs" />
    <img src="https://img.shields.io/badge/Always--On-%3C%2012%20KB-0F766E.svg" alt="Under 12 KB always-on budget" />
    <img src="https://img.shields.io/badge/Privacy-100%25%20Local%20Logs-0F172A.svg" alt="100% Local Privacy" />
  </p>
  <p><sub>Battle-tested daily in production by the engineering and ops workflows behind <a href="https://getapi.pro">GetAPI.pro</a>.</sub></p>
  <p>
    <a href="#quickstart">1-Min Tutorial</a> &bull;
    <a href="#zones">4-Zone Isolation</a> &bull;
    <a href="#bus">Zero-Copy Bus</a> &bull;
    <a href="#tips">Tips &amp; Prompts</a> &bull;
    <a href="#self-evolution">Self-Evolution</a> &bull;
    <a href="#clients">9 Clients</a> &bull;
    <a href="#deep-dive">Deep Dive</a> &bull;
    <a href="#safety">Safety &amp; FAQ</a>
  </p>
</div>

---

Most `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, and Cursor Rules setups collapse once real work spans multiple chats: always-on rules silently blow past token budgets, one thread flags shipped fixes as pending, small handovers skip live-code audits, manual prompt copy-pasting drops context, and global vs project rules fight each other.

**AgentOps OS** compiles **one bilingual source** into **9 AI coding tools** (`Antigravity`, `Claude Code`, `OpenAI Codex CLI`, `Cursor`, `Gemini CLI`, `Windsurf`, `GitHub Copilot`, `Cline`, `OpenCode`) with **4-zone physical rule isolation**, **one-command init & legacy refactor**, a **zero-copy ticket state machine (`ticket_bus.py`)**, **3 presets for every project type**, and a **self-sovereign local evolution engine**.

<a id="quickstart"></a>
## 1-Minute Zero-to-One Tutorial

### Step 1 - Install (Lossless Managed Blocks, Zero Overwrite)

```powershell
# Windows (PowerShell)
git clone --depth 1 https://github.com/zhongweiv/agent-ops-os.git "$HOME\.agent-ops-os\repo"
& "$HOME\.agent-ops-os\repo\install.ps1" -Tool antigravity -Lang en -Scope global -WithEvolution -Timezone UTC
```

```sh
# macOS / Linux
curl -fsSL https://raw.githubusercontent.com/zhongweiv/agent-ops-os/main/install.sh | sh -s -- --tool antigravity --lang en --scope global
```

Replace `antigravity` with `claude`, `codex`, `cursor`, `gemini`, `universal`, or `all`. Add `--scope project` to bundle self-contained scripts into `.agents/` so teammates can run them straight from a cloned repo.

### Step 2 - Start a New Project or Refactor a Legacy Repo

Open your first chat in any repo and say one sentence:

- **New project**: `"Initialize this project with AgentOps OS (make this chat Coordinator and spawn Dev)."`
- **Legacy project**: `"Audit and refactor this legacy project's chats and roles without deleting anything."`

Or run directly:

```sh
# Auto-detects web / mobile / desktop / game / backend / cli and picks minimal or engineering preset
python ./scripts/bootstrap_project.py init --project . --lang en --preset auto --with-design --apply

# Legacy repo: read-only table first, then apply safely (zero permanent deletes)
python ./scripts/bootstrap_project.py refactor --project . --lang en
python ./scripts/bootstrap_project.py refactor --project . --lang en --apply
```

### Step 3 - Zero-Copy Tickets & 1-Second Conflict Doctor

```sh
# Send a ticket to [Dev] (auto-pushes via `agentapi send-message` on Antigravity)
python ./scripts/ticket_bus.py send --project . --from coordinator --to dev \
  --title "Fix retry backoff" --mode commit-push --body "Audit live code and add unit tests."

# Know with 100% certainty what is still open or stale
python ./scripts/ticket_bus.py status --project . --open-only --stale-hours 24

# Audit .local gitignore, duplicated global OS, cross-zone rule conflicts & duplicate tracks
python ./scripts/bootstrap_project.py doctor --project .
```

<a id="zones"></a>
## 4-Zone Physical Rule Isolation (Zero Rule Conflicts)

Global updates, personal habits, team-shared rules, and local runtime state live in **four separate directories** with explicit precedence:

```text
~/.agent-ops-os/
  repo/                          # Zone 1 - Upstream Global OS (only refreshed on `install update`)
  local-rules/
    personal-rules.md            # Zone 2 - Your personal habits (never overwritten)
    evolution-local.md           # Zone 2 - Private cross-project lessons
    profile.json                 # Zone 2 - Custom miner regexes & redactions

<your-project>/
  AGENTS.md                      # Zone 3 - Thin project index (never paste global OS here)
  DESIGN.md                      # Zone 3 - Brand tokens & UI invariants (committed)
  .agentops/rules/
    project-rules.md             # Zone 3 - Team-shared custom project rules (committed)
  .local/                        # Zone 4 - GITIGNORED local runtime state (highest precedence)
    control-tower.md             #          Shared track roster & live ledger
    bus/REQ-XX.json              #          Persisted ticket state machine
    overrides.md                 #          Optional local-only overrides
    bootstrap-prompts/           #          Cross-IDE starter & calibration cards
```

**Precedence**: `Zone 4 (.local/) > Zone 3 (.agentops/rules/ & AGENTS.md) > Zone 2 (~/.agent-ops-os/local-rules/) > Zone 1 (Global OS)`. Core safety floors (zero secret leaks, confirm destructive/paid/external actions, reversible chat archiving) **cannot be weakened** in any higher zone. `bootstrap_project.py doctor` detects tracked `.local/` files, bloated/duplicated `AGENTS.md`, and conflicting directives automatically.

## Fits Every Project Type (3 Presets)

| Preset | Project Types | Default Tracks & Quality Bar |
| --- | --- | --- |
| `minimal` | CLI tools, scripts, libraries, solo apps | `[Coordinator]` + `[Dev]` - exit codes, `--dry-run`, cross-OS paths, SemVer |
| `engineering` | Web, Mobile App, Desktop, Game, Backend APIs | Core pair + on-demand `debug`, `infra`, `feature` - tailored QA (responsive/CLS, safe areas/offline, HiDPI/upgrades, frame pacing/save compat, `-race`/expand-first DDL) |
| `full-ops` | Commercial SaaS & growth teams | Adds on-demand `ops`, `seo`, `dist`, `ads`, `mail` with daily stop-loss & bounce safeguards |

<a id="bus"></a>
## Zero-Copy Ticket Bus (Stop Copy-Pasting Long Prompts)

| Tier | Best For | How Messages Travel |
| --- | --- | --- |
| **Tier 1** | Persistent Antigravity tracks | `ticket_bus.py` writes `.local/bus/REQ-XX.json` and calls `agentapi send-message` to wake the target track directly |
| **Tier 2** | One-shot parallel sprints | Native `/swarm` (shared `@mention` board) or `run_workflow` (typed schema returns) |
| **Tier 3** | Claude Code / Codex / Cursor / Gemini CLI | Same `.local/bus/REQ-XX.json`; send a 1-line pointer (`Read .local/bus/REQ-XX.json`) |

Full walkthrough: [docs/PROJECT_LIFECYCLE.md](./docs/PROJECT_LIFECYCLE.md).

<a id="tips"></a>
## Field-Tested Tips &amp; Ready-to-Use Prompts

### Daily Prompts You Can Paste Right Away

| Situation | Copy-Paste Prompt |
| --- | --- |
| Start a new repo | `Initialize this project with AgentOps OS: pin this chat as Coordinator, auto-detect project type, and spawn Dev.` |
| Clean up a messy old repo | `Audit this legacy project and show me the refactor table first. Do not overwrite AGENTS.md or delete any chat.` |
| Dispatch work cleanly | `Send a ticket via ticket_bus.py to Dev (mode: plan-only) for <goal>. Audit live code and callers before editing.` |
| Check what is still open | `Run ticket_bus.py status --open-only and bootstrap_project.py doctor, then list anything unclosed or conflicting.` |
| Replace an old module cleanly | `This rewrite is approved: delete the dead legacy files (Git keeps history) and sweep every caller in one pass.` |
| Turn a repeated annoyance into a rule | `Add this preference to Zone 2 personal-rules.md (or Zone 3 .agentops/rules/project-rules.md if team-wide) and run doctor.` |

### 8 Practical Habits That Keep Multi-Chat Projects Calm

1. **Start with 2 chats, not 9.** Pin only `[Coordinator]` and `[Dev]` on Day 1. Add `[Debug]`, `[Ops]`, `[SEO]`, or `[Feature-Short]` only when daily noise or KPI ownership justifies a dedicated track.
2. **Match collaboration weight to risk.** Clear low-risk tweaks go straight to `[Dev]` (still audit live code first); billing, auth, DDL, or contract changes start in `plan-only` dual review; multi-day flagship work belongs in a separate `git worktree`; one-shot parallel sweeps belong in `/swarm` or `run_workflow`.
3. **Keep `AGENTS.md` thin and route models intentionally.** Never paste the global OS into project `AGENTS.md` — keep details in `.agentops/rules/` and on-demand skills so always-on context stays crisp (`< 12 KB`). Use `pro` for architecture/coding/reviews and `flash` for routine patrols.
4. **Migrate legacy repos without fear.** Always preview `refactor` before `--apply`. Kept chats get a calibration prompt card so they switch into their new boundary without losing context; retired chats are archived reversibly, never deleted.
5. **Put rules in the right zone the first time.** Personal tone/style belongs in Zone 2 (`~/.agent-ops-os/local-rules/personal-rules.md`), repo stack/branch/deploy conventions belong in Zone 3 (`.agentops/rules/project-rules.md`), and machine-local aliases/tickets belong in Zone 4 (`.local/`). Run `doctor` whenever rules feel contradictory.
6. **Verify beyond green builds.** Builds and HTTP `200` never prove UX or data correctness. Require screenshots/device checks for UI, a 1:1 consumer fan-out checklist whenever a shared backend API changes, and generate/QA media assets locally before uploading to production.
7. **Let weekly evolution stay tidy.** Run `mine_evolution.py --dry-run` before editing `~/.agent-ops-os/profile.json` custom patterns and redactions. Keep `--reuse-conversation` enabled on scheduled patrols so you never accumulate 50 identical threads.
8. **Try safely, leave cleanly.** Use `--scope project` to test AgentOps OS inside a single repository first. When you are done, `install.sh uninstall --tool all` removes only AgentOps OS blocks and leaves your own rules, custom skills, and Cursor `.mdc` files untouched.

<a id="self-evolution"></a>
## Self-Sovereign Evolution Engine (No Maintainer Lock-In)

```mermaid
flowchart LR
    subgraph UP["Zone 1 - Upstream Baseline (install update)"]
        S["Single Source (core/en & core/zh)"] --> B["build_adapters.py"]
        B --> IDE["9 Client Adapters (< 12 KB core)"]
    end

    subgraph ME["Zone 2 - Your Private Habit Loop (Never Overwritten)"]
        L["Streamed Local Logs (Antigravity / Codex / Claude)"] --> M["mine_evolution.py (32 MB bounded + Redacted)"]
        P["~/.agent-ops-os/profile.json"] --> M
        M --> R["Weekly Report (~/.agent-ops-os/reports/)"]
        R --> O["personal-rules.md & evolution-local.md"]
    end

    O -->|"Personal Habit Overlay"| IDE
```

```sh
python scripts/mine_evolution.py --init-profile
python scripts/mine_evolution.py --dry-run
python scripts/setup_evolution.py --client antigravity --lang en --tz America/New_York --day sun --hour 22
```

Supports `antigravity` (defaults to `--reuse-conversation` so sidebars stay clean), `windows-task`, `macos-launchd`, and `linux-cron`. See [docs/SELF_EVOLUTION.md](./docs/SELF_EVOLUTION.md).

<a id="clients"></a>
## 9-Client Compatibility Matrix (Real Auto-Loading)

| Client | How `install_helper.py` Wires It (Lossless Managed Blocks) | Bundled Standalone Scripts |
| --- | --- | --- |
| **Antigravity** | Native plugin (`adapters/antigravity/` & `adapters/antigravity-zh/`) | Yes |
| **Claude Code** | `skills/` + `CLAUDE.agent-ops-os.md` + managed `@` import in `CLAUDE.md` | Yes |
| **OpenAI Codex CLI** | `skills/` + managed core block in `AGENTS.md` | Yes |
| **Cursor** | Prefixed `.cursor/rules/agentops-*.mdc` + `.agents/skills/` | Yes |
| **Gemini CLI** | `skills/` + managed core block in `GEMINI.md` | Yes |
| **Windsurf / Copilot / Cline / OpenCode** | Managed blocks in `AGENTS.md`, `.windsurfrules`, `.github/copilot-instructions.md` + `.clinerules/agent-ops-os.md` | Yes |

### Update Anytime (Zero Overwrite)

```sh
sh ~/.agent-ops-os/repo/install.sh update --tool antigravity --lang en
```

### Default Scope, Disable & Lossless Uninstall

- **Is global active by default?** Yes when installed with `--scope global` (default). Prefer `--scope project` if you want AgentOps OS active inside one repository only without affecting any other project.
- **Temporarily disable**: In Antigravity, toggle it off live under Customizations / Plugins (`customization://agent-ops-os`). For project-scoped installs, rename or remove the managed block in that repo's rule file.
- **Lossless uninstall** (strips only AgentOps OS managed blocks and allowlisted skill folders — never deletes your own rules, custom skills, or Cursor `.mdc` files; keeps `~/.agent-ops-os/local-rules/` unless you pass `--purge` / `-Purge`):

```sh
# macOS / Linux (add --purge to also remove personal-rules.md, profile.json & reports)
sh ~/.agent-ops-os/repo/install.sh uninstall --tool all
sh ~/.agent-ops-os/repo/install.sh uninstall --tool all --purge
```

```powershell
# Windows PowerShell (add -Purge to also remove personal overlay & local schedule files)
& "$HOME\.agent-ops-os\repo\install.ps1" -Action uninstall -Tool all
& "$HOME\.agent-ops-os\repo\install.ps1" -Action uninstall -Tool all -Purge
```

<a id="deep-dive"></a>
## Deep Dive

<details>
  <summary><strong>Playbook: 7 Chapters + 34 Anonymized Production Lessons</strong></summary>

  - Always-on Core OS: [core/en/core-os.md](./core/en/core-os.md) (`< 7 KB`)
  - [01 - Multi-Track Org, 3 Presets & Zero-Copy Ticket Bus](./core/en/playbook/references/01-multi-track-org-and-control-tower.md)
  - [02 - 12-Gate Delivery Lifecycle & Dual Review](./core/en/playbook/references/02-lifecycle-gates-and-dual-review.md)
  - [03 - Architecture Anti-Regression, Contract Fan-Out & Dead-Code Cleanup](./core/en/playbook/references/03-architecture-and-anti-regression.md)
  - [04 - UI/UE, All-Type Acceptance Matrix & Full-State Sweep](./core/en/playbook/references/04-ui-ux-and-visual-acceptance.md)
  - [05 - Zero-Downtime Deploy, Reuse-Conversation & Hygiene](./core/en/playbook/references/05-deploy-ops-security-and-hygiene.md)
  - [06 - Growth, Content, SEO/GEO, Daily Stop-Loss Ads & Community](./core/en/playbook/references/06-growth-content-ads-and-community.md)
  - [07 - 4-Layer Taxonomy, 4-Zone Isolation & Dual-Track Evolution](./core/en/playbook/references/07-rule-taxonomy-and-evolution.md)
  - [Evolution Log (`EVO-001` - `EVO-034`)](./core/en/playbook/references/evolution-log.md)
</details>

<details>
  <summary><strong>15 Single-Topic Operational Modules (<code>core/en/modules/</code>)</strong></summary>

  - [agentops-init.md](./core/en/modules/agentops-init.md) - presets, init, legacy refactor, `doctor`
  - [agentops-bus.md](./core/en/modules/agentops-bus.md) - zero-copy ticket state machine & `agentapi` push
  - [pre-change-deep-audit.md](./core/en/modules/pre-change-deep-audit.md)
  - [zero-downtime-deploy.md](./core/en/modules/zero-downtime-deploy.md)
  - [paid-testing-policy.md](./core/en/modules/paid-testing-policy.md)
  - [dev-delivery-status-report.md](./core/en/modules/dev-delivery-status-report.md)
  - [copyable-prompts-codeblock.md](./core/en/modules/copyable-prompts-codeblock.md)
  - [seo-geo-content-standards.md](./core/en/modules/seo-geo-content-standards.md)
  - [mobile-content-formatting.md](./core/en/modules/mobile-content-formatting.md)
  - [visual-generation-craft.md](./core/en/modules/visual-generation-craft.md)
  - [browser-and-desktop-routing.md](./core/en/modules/browser-and-desktop-routing.md)
  - [browser-tab-cleanup.md](./core/en/modules/browser-tab-cleanup.md)
  - [proactive-browser-check.md](./core/en/modules/proactive-browser-check.md)
  - [deliverable-folder-open.md](./core/en/modules/deliverable-folder-open.md)
  - [manual-upload-shortcut.md](./core/en/modules/manual-upload-shortcut.md)
</details>

<details>
  <summary><strong>Starter &amp; Rule-Zone Templates (<code>templates/</code>)</strong></summary>

  - [project-rules.template.md](./templates/project-rules.template.md) - Zone 3 team rules (`.agentops/rules/project-rules.md`)
  - [project-AGENTS.md](./templates/project-AGENTS.md) - thin repo index
  - [project-DESIGN.md](./templates/project-DESIGN.md) - design tokens & dual-theme lock
  - [control-tower.template.md](./templates/control-tower.template.md) - Zone 4 track ledger
  - [cloud-safety.example.md](./templates/cloud-safety.example.md) - local-only cloud guardrails
  - [evolution-local.template.md](./templates/evolution-local.template.md) - private lessons log
  - [personal-rules.template.md](./templates/personal-rules.template.md) - Zone 2 personal habit overlay
  - [evolution-profile.example.json](./templates/evolution-profile.example.json) - custom regex & redaction config
</details>

<a id="safety"></a>
<details>
  <summary><strong>Privacy, Security &amp; 10-Gate CI FAQ</strong></summary>

  - **Does `mine_evolution.py` upload logs or freeze on huge files?** Never. It streams line-by-line with a bounded 32 MB tail window, supports real Antigravity/Codex/Claude schemas, strips template noise, scrubs sensitive strings locally, and writes reports only under `~/.agent-ops-os/reports/`.
  - **Does `ticket_bus.py` bypass approvals?** Never. It wakes the target track via `agentapi send-message`; destructive writes, external sends, payments, and unapproved permissions still require human confirmation.
  - **What do the 10 CI gates check?** (1) Zero-leak privacy (public attribution allowlisted strictly to README/CHANGELOG); (2) relative links & HTML `<img>` paths; (3) 1:1 `core/en` & `core/zh` parity; (4) `< 12 KB` compiled always-on cap; (5) `plugin.json` schema allowlist; (6) symbol hygiene; (7) clean Git noreply author; (8) `1280x640` PNG banner & bilingual docs pair; (9) Python `py_compile` syntax across scripts & bundled adapters + zero duplicate module names; (10) zero adapter drift.
</details>

## Origin

AgentOps OS was distilled from daily multi-track production engineering, dual-review releases, zero-downtime operations, and multi-channel growth workflows behind [GetAPI.pro](https://getapi.pro). All private business data, keys, internal domains, and vendor configs are completely stripped and guarded by automated CI privacy checks — leaving a clean, reusable operating system for any team or solo builder.

## License

[MIT](./LICENSE) - Copyright (c) 2027 zhongweiv | See [CONTRIBUTING.md](./CONTRIBUTING.md), [SECURITY.md](./SECURITY.md), and [CHANGELOG.md](./CHANGELOG.md).
