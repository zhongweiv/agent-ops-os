<div align="center">
  <img src="./assets/hero-banner.png" alt="AgentOps OS" width="100%" />
  <br /><br />
  <h3>Run your AI coding chats like a disciplined engineering team.</h3>
  <p>Structured dual review, 4-zone isolated rules, a zero-copy ticket bus &amp; local self-evolution.<br />One lightweight core (<code>&lt; 12 KB</code>) compiled for 9 AI coding tools.</p>
  <p>
    <img src="./assets/brand-mark.svg" alt="GetAPI.PRO" width="18" height="18" align="absmiddle" />
    &nbsp;Open-sourced by <a href="https://getapi.pro"><strong>GetAPI.PRO</strong></a> &mdash; unified AI model API gateway built with this operating system.
  </p>
  <p>
    <a href="https://getapi.pro"><img src="https://img.shields.io/badge/Built%20by-GetAPI.PRO-0F172A?style=flat-square&labelColor=0D9488" alt="Built by GetAPI.PRO" /></a>
    <a href="https://zhongweiv.github.io/agent-ops-os/"><img src="https://img.shields.io/badge/Docs-Online-0F766E?style=flat-square" alt="Documentation" /></a>
    <a href="https://github.com/zhongweiv/agent-ops-os/releases"><img src="https://img.shields.io/github/v/release/zhongweiv/agent-ops-os?style=flat-square&color=38BDF8" alt="Release" /></a>
    <a href="https://github.com/zhongweiv/agent-ops-os/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/zhongweiv/agent-ops-os/ci.yml?branch=main&style=flat-square&label=CI" alt="CI" /></a>
    <a href="./LICENSE"><img src="https://img.shields.io/badge/License-MIT-0F172A?style=flat-square" alt="MIT License" /></a>
  </p>
  <p>
    <strong>English</strong> &middot; <a href="./README.zh-CN.md">简体中文</a>
    &nbsp;&nbsp;|&nbsp;&nbsp;
    <a href="https://zhongweiv.github.io/agent-ops-os/">Docs</a> &middot;
    <a href="#quickstart">Quickstart</a> &middot;
    <a href="#architecture">Architecture</a> &middot;
    <a href="#clients">Clients</a> &middot;
    <a href="#documentation">Guides</a>
  </p>
</div>

---

## Why AgentOps OS

Single-file `AGENTS.md` / `CLAUDE.md` setups break once real engineering spans multiple chats. AgentOps OS replaces ad-hoc prompting with four hard invariants:

| What breaks in multi-chat setups | How AgentOps OS fixes it |
| --- | --- |
| Always-on rules quietly bloat past token limits | One bilingual source compiles to `< 12 KB` core files across all 9 clients |
| Parallel chats collide or repeat shipped work | One `[Dev]` write owner; every handover audits live `git`, source, and state first |
| Copy-pasting long prompts drops context & receipts | `agentops send` writes `.local/bus/REQ-XX.json` and wakes Antigravity tracks directly |
| Updates wipe personal or team rules | 4-zone physical separation plus lossless managed-block install and uninstall |

<a id="architecture"></a>
## Architecture at a Glance

<p align="center">
  <img src="./assets/architecture-overview.png" alt="AgentOps OS Architecture: Multi-Track Bus, 4-Zone Rules, Self-Evolution" width="100%" />
</p>

| Zone | Path | Owner | Git | Precedence |
| --- | --- | --- | --- | --- |
| **Zone 1 &middot; Global OS** | `~/.agent-ops-os/repo/` | Upstream | No | 1 (baseline) |
| **Zone 2 &middot; Personal** | `~/.agent-ops-os/local-rules/` | You | No | 2 (kept on update) |
| **Zone 3 &middot; Project** | `.agentops/rules/project-rules.md` + thin `AGENTS.md` | Team | Yes | 3 |
| **Zone 4 &middot; Local State** | `.local/` (`control-tower.md`, `bus/REQ-XX.json`) | Machine | Never | 4 (highest) |

> Core safety floors (zero secret leaks, confirm destructive/paid/external actions, reversible chat archiving) **cannot be weakened** in any higher zone.

<a id="quickstart"></a>
## 30-Second Quickstart

### 1. Install the Unified `agentops` CLI

**macOS / Linux**

```sh
curl -fsSL https://raw.githubusercontent.com/zhongweiv/agent-ops-os/main/install.sh | \
  sh -s -- --tool antigravity --lang en --scope global
export PATH="$HOME/.agent-ops-os/bin:$PATH"
```

**Windows (PowerShell)**

```powershell
git clone --depth 1 https://github.com/zhongweiv/agent-ops-os.git "$HOME\.agent-ops-os\repo"
& "$HOME\.agent-ops-os\repo\install.ps1" -Tool antigravity -Lang en -Scope global
$env:Path = "$HOME\.agent-ops-os\bin;" + $env:Path
```

Swap `antigravity` for `claude`, `codex`, `cursor`, `gemini`, `universal`, or `all`.

### 2. Initialize a New Repo or Refactor a Legacy One

Say it in plain English inside your first chat &mdash; or run the CLI directly from the repo root:

```sh
# New project (auto-detects stack & nested repos, picks minimal or engineering preset)
agentops init --project . --lang en --with-design --apply

# Legacy project (read-only migration table first; zero permanent chat deletes)
agentops refactor --project . --lang en
agentops refactor --project . --lang en --apply
```

### 3. Dispatch Work Without Copy-Pasting

```sh
agentops send --project . --from coordinator --to dev \
  --title "Fix retry backoff" --mode commit-push \
  --body "Audit live code and callers first, then add unit tests."

agentops status --project . --open-only --stale-hours 24
agentops doctor --project .
```

```text
Created REQ-01 -> .local/bus/REQ-01.json
State: OPEN | Push: delivered (native) to 22222222

AgentOps OS Doctor | Project: my-app | Type: web | main @ a1b2c3d
  [PASS] gitignore .local/        ok
  [PASS] Zone3 .agentops/rules/   ok
  [PASS] no duplicated global OS  ok
  [PASS] no cross-zone conflicts  ok
  [WARN] ticket bus closure       1 open ticket(s) in .local/bus/
```

<a id="clients"></a>
## Adaptive Presets &amp; 9-Client Support

| Preset | Typical Fit | Tracks | Verification Focus |
| --- | --- | --- | --- |
| `minimal` | CLIs, libraries, scripts | `[Coordinator]`, `[Dev]` | Exit codes, `--dry-run`, cross-OS paths, SemVer |
| `engineering` | Apps, web, games, APIs | Core pair + on-demand `debug`, `infra`, `feature` | Viewports/CLS, safe areas, HiDPI, frame pacing, `-race`/DDL |
| `full-ops` | Commercial products | Adds on-demand `ops`, `seo`, `dist`, `ads`, `mail` | Daily stop-loss gates, draft review, bounce hygiene |

| Client | Integration Method (Zero Overwrite) |
| --- | --- |
| **Antigravity** | Native plugin + direct `agentapi` wake-up + `ConversationService` init/refactor |
| **Claude Code** | `skills/` + `CLAUDE.agent-ops-os.md` + managed `@` import in `CLAUDE.md` |
| **OpenAI Codex CLI** | `skills/` + managed core block in `AGENTS.md` |
| **Cursor** | Prefixed `.cursor/rules/agentops-*.mdc` + `.agents/skills/` |
| **Gemini CLI** | `skills/` + managed core block in `GEMINI.md` |
| **Windsurf &middot; Copilot &middot; Cline &middot; OpenCode** | Managed blocks in `.windsurfrules`, `.github/copilot-instructions.md`, `AGENTS.md`, and `.clinerules/agent-ops-os.md` |

> [!TIP]
> **Global by default, effortless to turn off.** Pass `--scope project` to test inside one repository only. Disable live anytime in Antigravity (`customization://agent-ops-os`). Remove cleanly with `agentops uninstall --tool all` &mdash; your own rules, custom skills, and non-`agentops-` Cursor `.mdc` files remain untouched (`--purge` also deletes `~/.agent-ops-os/local-rules/` and `bin/`).

<a id="documentation"></a>
## Documentation &amp; Ready-to-Use Prompts

Full searchable docs site: **[zhongweiv.github.io/agent-ops-os](https://zhongweiv.github.io/agent-ops-os/)**

| Guide | Reference |
| --- | --- |
| [Quickstart (30s)](./docs/guide/quickstart.md) | [CLI Reference (`agentops`)](./docs/reference/cli.md) |
| [Multi-Track &amp; Ticket Bus](./docs/guide/multi-track.md) | [Architecture, 10 CI Gates &amp; Tests](./docs/reference/architecture.md) |
| [4-Zone Rule Isolation](./docs/guide/rule-zones.md) | [7-Chapter Playbook (`EVO-001` - `EVO-039`)](./core/en/playbook/references/evolution-log.md) |
| [Self-Evolution Engine](./docs/guide/self-evolution.md) | [Testing &amp; Verification Matrix (3-OS CI &amp; `agentops verify`)](./docs/reference/testing.md) |
| [9 Clients, Scope &amp; Uninstall](./docs/guide/clients.md) | [15 On-Demand Modules](./core/en/modules/) &middot; [Daily Prompts](./docs/guide/tips.md) |

<details>
  <summary><strong>4 high-leverage prompts to paste directly into chat</strong></summary>

  - **Bootstrap**: `Initialize this project with AgentOps OS: pin this chat as Coordinator, detect project type, and spawn Dev.`
  - **Legacy refactor**: `Run agentops refactor in preview mode first and show me the table. Never overwrite AGENTS.md or delete any chat.`
  - **Risky change**: `Send a plan-only ticket via agentops send to Dev for <goal>. Audit live code and callers before editing.`
  - **Status check**: `Run agentops status --open-only and agentops doctor, then report anything open or conflicting.`
</details>

<details>
  <summary><strong>Local self-evolution (offline, zero telemetry)</strong></summary>

  `agentops evolve` streams Antigravity, Codex, and Claude Code session logs line-by-line (32 MB tail cap), filters template noise, redacts emails/URLs/paths/tokens/IPs locally, and writes candidate habits under `~/.agent-ops-os/reports/`. Schedule weekly runs on Antigravity (`--reuse-conversation`), Windows Task Scheduler, macOS `launchd`, or Linux `cron` via `agentops schedule`. See [Self-Evolution Guide](./docs/guide/self-evolution.md).
</details>

---

## Built by GetAPI.PRO

<table>
  <tr>
    <td width="56" align="center" valign="middle">
      <a href="https://getapi.pro"><img src="./assets/brand-mark.svg" alt="GetAPI.PRO" width="36" height="36" /></a>
    </td>
    <td>
      <strong><a href="https://getapi.pro">GetAPI.PRO</a></strong> &mdash; Unified AI model API gateway built with native protocol passthrough, single unified balance across text, image, video &amp; audio models, and zero data retention.<br />
      <sub>AgentOps OS was distilled directly from GetAPI.PRO&rsquo;s daily multi-track engineering, dual-review releases, and zero-downtime operations. All private data, keys, and internal configs are stripped and guarded by 10 automated CI gates plus real installer E2E checks across Ubuntu, macOS, and Windows.</sub><br />
      <sub><a href="https://getapi.pro">GetAPI.PRO</a> &middot; <a href="https://getapi.pro/models">Models</a> &middot; <a href="https://getapi.pro/docs">API Docs</a> &middot; <a href="https://github.com/getapi-pro">GitHub</a></sub>
    </td>
  </tr>
</table>

<p align="center">
  <sub><a href="./LICENSE">MIT License</a> &middot; Copyright &copy; 2027 zhongweiv &middot; <a href="./CONTRIBUTING.md">Contributing</a> &middot; <a href="./SECURITY.md">Security</a> &middot; <a href="./CHANGELOG.md">Changelog</a></sub>
</p>
