<div align="center">
  <img src="./assets/hero-banner.png" alt="AgentOps OS - Self-Evolving Multi-Track Agent OS" width="100%" />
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
    <img src="https://img.shields.io/badge/Always--On-%3C%2012%20KB-0F766E.svg" alt="Under 12 KB always-on budget" />
    <img src="https://img.shields.io/badge/Privacy-100%25%20Local%20Logs-0F172A.svg" alt="100% Local Privacy" />
  </p>
  <p>
    <a href="#why">Why AgentOps OS</a> &bull;
    <a href="#bootstrap">Init &amp; Refactor</a> &bull;
    <a href="#self-evolution">Self-Evolution</a> &bull;
    <a href="#install">Quick Install</a> &bull;
    <a href="#clients">6 Clients</a> &bull;
    <a href="#deep-dive">Deep Dive</a> &bull;
    <a href="#safety">Safety &amp; FAQ</a>
  </p>
</div>

---

Most `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, and Cursor Rules setups collapse once real production work spans parallel chats: always-on rules silently blow past context caps, one thread reports shipped fixes as pending, small handovers skip live-code audits and break `main`, and finished tasks vanish without receipts.

**AgentOps OS** compiles **one bilingual source** into **six AI coding clients** (`Antigravity`, `Claude Code`, `OpenAI Codex CLI`, `Cursor`, `Gemini CLI`, and `Windsurf` / `Copilot` / `Cline` / `OpenCode`), adds a **12-gate dual-review workflow**, enforces a **`< 12 KB` always-on budget**, and ships a **self-sovereign local evolution engine** so your rules grow from your own habits without waiting on upstream updates.

<a id="why"></a>
## Why AgentOps OS

| Real Multi-Track Failure Mode | How AgentOps OS Prevents It |
| --- | --- |
| Always-on rules bloat past token caps and get silently hidden | 4-layer taxonomy keeps compiled core docs strictly `< 12 KB`; heavy guides load on demand |
| Parallel chats cite stale summaries and flag shipped work as pending | Anti-staleness rule requires live `git`/code/endpoint checks before asserting status |
| "Small fix" handovers skip review and ship silent regressions | Mandatory 100% live-code audit before editing; risky or flawed items pause for dual review |
| Cross-track prompts lose order, timing, version, and closure | Timestamped ticket headers, direct links, wave ordering, supersede tags, and return receipts |
| In-place container restarts trigger `502` bursts and disk bloat | Universal 6-step zero-downtime swap plus single latest-good backup retention |
| Switching AI IDEs or CLIs means rewriting every rule from scratch | One single source (`core/en` & `core/zh`) compiles cleanly into 6 native client bundles |

<a id="bootstrap"></a>
## One-Command Project Bootstrap &amp; Legacy Refactor

Don't guess which chat to open first. AgentOps OS enforces one golden rule: **establish `[Coordinator]` first, and let `[Coordinator]` create, deduplicate, and register every other track.**

```sh
# New project: promote & pin Coordinator, spawn & pin Dev, write AGENTS.md & control tower
python ~/.agent-ops-os/repo/scripts/bootstrap_project.py init --project . --lang en --with-design --apply

# Legacy project (read-only audit table first; zero permanent deletes)
python ~/.agent-ops-os/repo/scripts/bootstrap_project.py refactor --project . --lang en
python ~/.agent-ops-os/repo/scripts/bootstrap_project.py refactor --project . --lang en --apply

# Later, from Coordinator only: spawn a specialist or isolated feature branch track
python ~/.agent-ops-os/repo/scripts/bootstrap_project.py spawn --role debug --project . --lang en --apply
```

Or just tell your first chat: **`"Initialize this project with AgentOps OS"`** or **`"Refactor this legacy project's chats and roles without deleting history"`**. Works natively via Antigravity `ConversationService`, and generates ready-to-paste prompt cards under `.local/bootstrap-prompts/` on Claude Code, Codex, Cursor, Gemini CLI, and Universal tools. See [docs/PROJECT_LIFECYCLE.md](./docs/PROJECT_LIFECYCLE.md).

<a id="self-evolution"></a>
## Self-Sovereign Evolution Engine (No Maintainer Lock-In)

You do **not** have to depend on the maintainer's workflow or release schedule. AgentOps OS isolates upstream engineering baselines from your own personal habits so both evolve cleanly without overwriting each other.

```mermaid
flowchart LR
    subgraph UP["Upstream Public Baseline (install update)"]
        S["Single Source (core/en & core/zh)"] --> B["build_adapters.py"]
        B --> IDE["6 Client Adapters (< 12 KB core)"]
    end

    subgraph ME["Your Private Local Track (Never Overwritten)"]
        L["Local Logs (Antigravity / Claude / Codex)"] --> M["mine_evolution.py (Offline + Redacted)"]
        P["~/.agent-ops-os/profile.json"] --> M
        M --> R["Weekly Report (~/.agent-ops-os/reports/)"]
        R --> O["personal-rules.md & evolution-local.md"]
    end

    O -->|"Personal Habit Overlay"| IDE
```

Start your own private evolution loop in 10 seconds:

```sh
# 1. Create ~/.agent-ops-os/profile.json, personal-rules.md & evolution-local.md
python scripts/mine_evolution.py --init-profile

# 2. Preview redacted habit & correction signals across your local logs
python scripts/mine_evolution.py --dry-run

# 3. Generate a private weekly schedule (antigravity | windows-task | macos-launchd | linux-cron)
python scripts/setup_evolution.py --client antigravity --lang en --tz America/New_York --day sun --hour 22
```

Read the full walkthrough in [docs/SELF_EVOLUTION.md](./docs/SELF_EVOLUTION.md).

<a id="install"></a>
## 5-Second Quick Install & Lossless Update

### Windows (PowerShell)

```powershell
# Quick global install (Antigravity native plugin, English default)
irm https://raw.githubusercontent.com/zhongweiv/agent-ops-os/main/install.ps1 | iex

# Full control: choose client, language, scope, and scaffold weekly personal evolution
git clone --depth 1 https://github.com/zhongweiv/agent-ops-os.git "$HOME\.agent-ops-os\repo"
& "$HOME\.agent-ops-os\repo\install.ps1" -Tool antigravity -Lang en -Scope global -WithEvolution -Timezone UTC
```

### macOS / Linux

```sh
# Global install + non-destructive personal profile setup
curl -fsSL https://raw.githubusercontent.com/zhongweiv/agent-ops-os/main/install.sh | sh -s -- --tool antigravity --lang en --scope global

# Also generate a local weekly self-evolution schedule
curl -fsSL https://raw.githubusercontent.com/zhongweiv/agent-ops-os/main/install.sh | sh -s -- --tool claude --lang en --with-evolution --tz UTC
```

Pass `--tool` / `-Tool` as `antigravity`, `claude`, `codex`, `cursor`, `gemini`, `universal`, or `all`. Add `--scope project` / `-Scope project` to install into `.agents/` for team-wide repository sharing.

### Update Anytime (Zero Overwrite)

```sh
sh ~/.agent-ops-os/repo/install.sh update --tool antigravity --lang en
```

Your project `AGENTS.md`, `DESIGN.md`, `.local/control-tower.md`, private cloud rules, `profile.json`, `personal-rules.md`, and `evolution-local.md` are **never overwritten**.

<a id="clients"></a>
## 6-Client Compatibility Matrix

| Client | Generated Bundle | Personal Overlay Wiring | Coverage |
| --- | --- | --- | --- |
| **Antigravity** | `adapters/antigravity/` & `adapters/antigravity-zh/` (Native Plugin) | Short pointer in `~/.gemini/config/rules/` (`always_on < 16 KB`) | Full (plugin + 6-step track bootstrap) |
| **Claude Code** | `CLAUDE.md` + `skills/*/SKILL.md` | `@~/.agent-ops-os/local-rules/personal-rules.md` | ~95% (multi-terminal / `worktree`) |
| **OpenAI Codex CLI** | `AGENTS.md` + `skills/*/SKILL.md` | Reference from `~/.codex/AGENTS.md` | ~95% |
| **Cursor** | `AGENTS.md` + `.cursor/rules/*.mdc` | Sync reviewed items to `.cursor/rules/99-personal.mdc` | ~90% |
| **Gemini CLI** | `GEMINI.md` + `skills/*/SKILL.md` | Reference from `~/.gemini/GEMINI.md` | ~90% |
| **Windsurf / Copilot / OpenCode / Cline** | `AGENTS.md` + `.windsurfrules` + `.github/copilot-instructions.md` | Append reviewed bullets (keep private rules gitignored) | ~85-90% |

<a id="deep-dive"></a>
## Deep Dive

<details>
  <summary><strong>Playbook: 7 Chapters + 26 Anonymized Production Lessons</strong></summary>

  - Always-on Core OS: [core/en/core-os.md](./core/en/core-os.md) (`< 7 KB`)
  - [01 - Multi-Track Org, 6-Step Conversation Bootstrap & Control Tower](./core/en/playbook/references/01-multi-track-org-and-control-tower.md)
  - [02 - 12-Gate Delivery Lifecycle & Dual Review](./core/en/playbook/references/02-lifecycle-gates-and-dual-review.md)
  - [03 - Architecture Anti-Regression, Reliability & Security](./core/en/playbook/references/03-architecture-and-anti-regression.md)
  - [04 - UI/UE, Visual Consistency & Multi-Viewport QA](./core/en/playbook/references/04-ui-ux-and-visual-acceptance.md)
  - [05 - Zero-Downtime Deploy, Authorization & Hygiene](./core/en/playbook/references/05-deploy-ops-security-and-hygiene.md)
  - [06 - Growth, Content, SEO/GEO, Paid Ads & Community](./core/en/playbook/references/06-growth-content-ads-and-community.md)
  - [07 - 4-Layer Rule Taxonomy & Dual-Track Evolution SOP](./core/en/playbook/references/07-rule-taxonomy-and-evolution.md)
  - [Evolution Log (`EVO-001` - `EVO-026`)](./core/en/playbook/references/evolution-log.md)
</details>

<details>
  <summary><strong>14 Single-Topic Operational Modules (<code>core/en/modules/</code>)</strong></summary>

  - [agentops-init.md](./core/en/modules/agentops-init.md) - one-command new-project init, legacy refactor & Coordinator track spawner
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
  <summary><strong>Starter &amp; Personal Evolution Templates (<code>templates/</code>)</strong></summary>

  - [project-AGENTS.md](./templates/project-AGENTS.md) - Layer D project rules starter
  - [project-DESIGN.md](./templates/project-DESIGN.md) - design tokens & dual-theme lock starter
  - [control-tower.template.md](./templates/control-tower.template.md) - shared multi-track ledger
  - [cloud-safety.example.md](./templates/cloud-safety.example.md) - local-only cloud safety template
  - [evolution-local.template.md](./templates/evolution-local.template.md) - private project lesson log
  - [personal-rules.template.md](./templates/personal-rules.template.md) - personal habit overlay
  - [evolution-profile.example.json](./templates/evolution-profile.example.json) - custom regex, extra log paths, and redaction config
</details>

<a id="safety"></a>
<details>
  <summary><strong>Privacy, Security &amp; 9-Gate CI FAQ</strong></summary>

  - **Does `mine_evolution.py` upload my chat logs?** Never. It scans local `.jsonl` files read-only by byte offset, scrubs emails/URLs/paths/tokens/IPs (plus your `custom_redactions`), and writes Markdown reports locally to `~/.agent-ops-os/reports/`.
  - **Does `setup_evolution.py` push changes to GitHub?** Never. Every generated schedule only reads your local logs and drafts updates inside `~/.agent-ops-os/local-rules/`.
  - **What do the 9 CI gates verify?** (1) Privacy & zero-leak tokens/emails/paths/secrets/IPs; (2) relative links & HTML `<img>` paths; (3) 1:1 `core/en` & `core/zh` parity; (4) `< 12 KB` compiled always-on byte cap; (5) Antigravity `plugin.json` schema allowlist; (6) symbol hygiene; (7) clean Git noreply author check; (8) PNG banner integrity (`1280x640`) & bilingual `docs/` pair; (9) zero adapter drift.
  - **How do I validate locally before opening a PR?**

    ```sh
    python scripts/build_adapters.py
    python scripts/validate.py --check-adapters
    ```
</details>

## Contributing & Security

See [CONTRIBUTING.md](./CONTRIBUTING.md), [SECURITY.md](./SECURITY.md), and [CHANGELOG.md](./CHANGELOG.md).

## License

[MIT](./LICENSE) - Copyright (c) 2027 zhongweiv
