# Project Lifecycle: All-Type Init, Legacy Refactor, 4-Zone Rules & Zero-Copy Bus

[English](./PROJECT_LIFECYCLE.md) | [简体中文](./PROJECT_LIFECYCLE.zh-CN.md)

AgentOps OS enforces three simple invariants so parallel AI chats stay calm across any project type (Web, Mobile App, Desktop, Game, Backend, CLI):

1. **Coordinator creates all tracks** — establish `[Coordinator]` first; every other track is spawned, deduplicated, and registered by `[Coordinator]`.
2. **4-zone physical rule isolation** — global rules, personal habits, project team rules, and local runtime state live in separate directories so they never fight each other.
3. **Zero-copy ticket bus** — replace long pasted prompts with `.local/bus/REQ-XX.json` plus automatic `agentapi send-message` delivery.

## 1. 4-Zone Rule Directory Contract (Zero Conflicts)

| Zone | Path | Owner | Git? | Precedence |
| --- | --- | --- | --- | --- |
| **Zone 1 - Global OS** | `~/.agent-ops-os/repo/` (compiled into plugins / managed blocks) | Upstream `AgentOps OS` | No | **1 (baseline)** |
| **Zone 2 - Personal Overlay** | `~/.agent-ops-os/local-rules/` (`personal-rules.md`, `evolution-local.md`, `profile.json`) | Individual developer | No | **2** |
| **Zone 3 - Project Team Rules** | `<project>/.agentops/rules/` (`project-rules.md`) + thin `<project>/AGENTS.md` + `DESIGN.md` | Team | **Yes** | **3** |
| **Zone 4 - Local Runtime State** | `<project>/.local/` (`control-tower.md`, `bus/REQ-XX.json`, `overrides.md`, `evolution-local.md`) | Local machine | **Never** | **4 (highest)** |

Safety floors (no secret leaks, confirm destructive/paid/external actions, reversible chat archiving) **cannot be weakened** in Zones 2-4.

## 2. 3 Presets for 6 Project Types

| Preset | Best For | Active Roles |
| --- | --- | --- |
| `minimal` | CLI tools, scripts, libraries, solo experiments | `[Coordinator]` + `[Dev]` |
| `engineering` | Web, Mobile App, Desktop, Game, Backend APIs | Core pair + on-demand `debug`, `infra`, `feature` |
| `full-ops` | Commercial SaaS + active growth operations | Adds on-demand `ops`, `seo`, `dist`, `ads`, `mail` |

`bootstrap_project.py` auto-detects `game`, `mobile`, `desktop`, `web`, `backend`, or `cli` and embeds the matching verification bar.

## 3. Direct CLI Walkthrough

```sh
# New project (bundled script works standalone even without ~/.agent-ops-os/repo)
python ./scripts/bootstrap_project.py init --project . --lang en --preset auto --with-design --apply

# Legacy project (read-only migration table first; zero permanent deletes)
python ./scripts/bootstrap_project.py refactor --project . --lang en
python ./scripts/bootstrap_project.py refactor --project . --lang en --apply

# Coordinator-only extra track creation
python ./scripts/bootstrap_project.py spawn --role debug --project . --lang en --apply

# Zero-copy cross-track tickets & deterministic closure
python ./scripts/ticket_bus.py send --project . --from coordinator --to dev --title "Fix retry" --mode commit-push --body "Audit live code first."
python ./scripts/ticket_bus.py status --project . --open-only --stale-hours 24

# 1-second health & cross-zone conflict check
python ./scripts/bootstrap_project.py doctor --project .
```

## 4. Client Compatibility

- **Antigravity**: Full native automation via `ConversationService` (`init`/`refactor`/`spawn`) + `agentapi send-message` (`ticket_bus.py`).
- **Claude Code / OpenAI Codex CLI / Cursor / Gemini CLI / Windsurf / Copilot / Cline / OpenCode**: Managed-block auto-loading + `.local/bootstrap-prompts/` cards + 1-line `.local/bus/REQ-XX.json` relay.
