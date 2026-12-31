<div align="center">
  <img src="./adapters/antigravity/assets/logo.svg" alt="AgentOps OS" width="84" height="84" />
  <h1>AgentOps OS</h1>
  <p><strong>Self-evolving multi-track AI Agent Ops OS for Antigravity, Claude Code, Codex &amp; Cursor.</strong></p>
  <p>
    <a href="./README.md">English</a> |
    <a href="./README.zh-CN.md">简体中文</a>
  </p>
  <p>
    <a href="./LICENSE"><img src="https://img.shields.io/badge/License-MIT-0F172A.svg" alt="MIT License" /></a>
    <a href="https://github.com/zhongweiv/agent-ops-os/actions/workflows/ci.yml"><img src="https://github.com/zhongweiv/agent-ops-os/actions/workflows/ci.yml/badge.svg" alt="CI" /></a>
    <a href="https://github.com/zhongweiv/agent-ops-os/releases"><img src="https://img.shields.io/github/v/release/zhongweiv/agent-ops-os?color=38BDF8" alt="Release" /></a>
    <img src="https://img.shields.io/badge/Clients-6%20IDEs%20%26%20CLIs-1E293B.svg" alt="6 IDEs & CLIs" />
  </p>
</div>

---

Most `AGENTS.md` / `CLAUDE.md` setups break down the moment you run real production work across multiple parallel conversations: rules bloat past context budgets and get silently dropped, one thread reports "pending" tasks another thread already shipped, small handovers skip live-code review and break `main`, and finished tasks vanish without receipts.

**AgentOps OS** solves those failure modes with **one clean bilingual source** compiled into **six AI coding clients**, backed by a **12-gate dual-review lifecycle**, **strict `< 12 KB` always-on context hygiene**, and a **local-only cross-project evolution miner** that turns repeated mistakes into durable rules.

## Why AgentOps OS

| Real Multi-Track Failure Mode | How AgentOps OS Prevents It |
| --- | --- |
| Always-on rules bloat past token caps and get silently hidden | 4-layer taxonomy keeps compiled core rules strictly `< 12 KB` and loads heavy modules on demand |
| Parallel chats cite stale summaries and flag shipped work as pending | Anti-staleness rule forces live `git`/code/endpoint verification before calling anything pending or broken |
| "Small fix" handovers skip review and ship silent regressions | Mandatory 100% live-code audit before editing; risky or flawed items pause for dual-review sign-off |
| Cross-track prompts lose order, version, and closure | Timestamped ticket headers, direct links, wave ordering, supersede tags, and mandatory return receipts |
| In-place container restarts trigger `502` bursts and disk bloat | 6-step zero-downtime swap + single latest-good backup retention policy |
| Switching AI coding tools means rewriting every rule from scratch | One single source (`core/en` & `core/zh`) compiles cleanly to 6 mainstream tools |

## Architecture

```mermaid
flowchart TD
    S["Single Bilingual Source (core/en & core/zh)"] --> C["build_adapters.py"]
    C --> A1["Antigravity Native Plugin"]
    C --> A2["Claude Code (CLAUDE.md + skills)"]
    C --> A3["Codex CLI (AGENTS.md + skills)"]
    C --> A4["Cursor (.cursor/rules/*.mdc)"]
    C --> A5["Gemini CLI (GEMINI.md + skills)"]
    C --> A6["Universal (Windsurf / Copilot / OpenCode / Cline)"]

    L["Local Session Logs (Antigravity / Claude Code / Codex)"] --> M["mine_evolution.py (Offline + Redacted)"]
    M --> R["Private Weekly Candidate Report (~/.agent-ops-os/reports/)"]
    R --> V["validate.py (7-Gate Privacy, Link, Parity & Budget Check)"]
    V --> S
```

## 5-Second Quick Install

### Windows (PowerShell)

```powershell
# Antigravity global plugin (English default; pass -Lang zh for Simplified Chinese)
irm https://raw.githubusercontent.com/zhongweiv/agent-ops-os/main/install.ps1 | iex

# Install locally and choose tool/language/scope
git clone --depth 1 https://github.com/zhongweiv/agent-ops-os.git "$HOME\.agent-ops-os\repo"
& "$HOME\.agent-ops-os\repo\install.ps1" -Tool antigravity -Lang en -Scope global
```

### macOS / Linux

```sh
curl -fsSL https://raw.githubusercontent.com/zhongweiv/agent-ops-os/main/install.sh | sh -s -- --tool antigravity --lang en --scope global
```

Replace `--tool` with `claude`, `codex`, `cursor`, `gemini`, `universal`, or `all`. Pass `--scope project` to install into `.agents/` for team-wide repo sharing.

### Update Anytime (Never Overwrites Private Rules)

```sh
sh ~/.agent-ops-os/repo/install.sh update --tool antigravity --lang en
```

Your project-level `AGENTS.md`, `DESIGN.md`, `.local/control-tower.md`, private cloud rules, and `evolution-local.md` remain untouched.

## Supported AI Coding Clients

| Client | Generated Adapter | Coverage |
| --- | --- | --- |
| **Antigravity** | Native Plugin (`adapters/antigravity/` & `adapters/antigravity-zh/`) | Full (plugin + native conversation bootstrap SOP) |
| **Claude Code** | `CLAUDE.md` + `skills/*/SKILL.md` (`adapters/claude-code/`) | ~95% (multi-terminal / `worktree` tracks) |
| **OpenAI Codex CLI** | `AGENTS.md` + `skills/*/SKILL.md` (`adapters/codex/`) | ~95% |
| **Cursor** | `AGENTS.md` + `.cursor/rules/*.mdc` (`adapters/cursor/`) | ~90% |
| **Gemini CLI** | `GEMINI.md` + `skills/*/SKILL.md` (`adapters/gemini-cli/`) | ~90% |
| **OpenCode / Cline / Windsurf / Copilot** | `AGENTS.md` + `.windsurfrules` + `.github/copilot-instructions.md` (`adapters/universal/`) | ~85-90% |

## Core Contents

- **Always-on Core OS**: [core/en/core-os.md](./core/en/core-os.md) (`< 7 KB`)
- **Playbook (8 chapters + 24 anonymized lessons)**:
  - [01 - Multi-Track Org, 6-Step Conversation Bootstrap & Control Tower](./core/en/playbook/references/01-multi-track-org-and-control-tower.md)
  - [02 - 12-Gate Delivery Lifecycle & Dual Review](./core/en/playbook/references/02-lifecycle-gates-and-dual-review.md)
  - [03 - Architecture Anti-Regression, Reliability & Security](./core/en/playbook/references/03-architecture-and-anti-regression.md)
  - [04 - UI/UE, Visual Consistency & Multi-Viewport QA](./core/en/playbook/references/04-ui-ux-and-visual-acceptance.md)
  - [05 - Zero-Downtime Deploy, Authorization & Hygiene](./core/en/playbook/references/05-deploy-ops-security-and-hygiene.md)
  - [06 - Growth, Content, SEO/GEO, Paid Ads & Community](./core/en/playbook/references/06-growth-content-ads-and-community.md)
  - [07 - 4-Layer Rule Taxonomy & Auto-Evolution SOP](./core/en/playbook/references/07-rule-taxonomy-and-evolution.md)
  - [Evolution Log (`EVO-001` - `EVO-024`)](./core/en/playbook/references/evolution-log.md)
- **13 Single-Topic Modules**: [`core/en/modules/`](./core/en/modules/pre-change-deep-audit.md) covering pre-change audits, zero-downtime swaps, paid-test governance, SEO/GEO, mobile formatting, visual QA, handover tickets, delivery status reports, and browser hygiene.
- **Starter Templates**: [`templates/`](./templates/project-AGENTS.md) for `AGENTS.md`, `DESIGN.md`, `.local/control-tower.md`, private cloud safety rules, and `evolution-local.md`.

## Cross-Project Weekly Evolution Miner (Local & Redacted)

Run offline anytime (or attach to a weekly cron / Antigravity scheduled automation):

```sh
python scripts/mine_evolution.py --dry-run
python scripts/mine_evolution.py
```

The miner reads incremental offsets from local Antigravity, Claude Code, and Codex session logs, redacts emails/URLs/paths/keys/IPs locally, flags patterns recurring across `>=2` distinct conversations as `HIGH`, and writes a private candidate report to `~/.agent-ops-os/reports/`. Nothing leaves your machine.

## Verify Before Contributing

```sh
python scripts/build_adapters.py
python scripts/validate.py --check-adapters
```

See [CONTRIBUTING.md](./CONTRIBUTING.md), [SECURITY.md](./SECURITY.md), and [CHANGELOG.md](./CHANGELOG.md).

## License

[MIT](./LICENSE) - Copyright (c) 2027 zhongweiv
