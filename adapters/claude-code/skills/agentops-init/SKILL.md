---
name: agentops-init
description: >-
  One-command initialization for new projects (web, mobile, desktop, game, backend, CLI)
  and non-destructive chat/role refactoring for legacy projects, plus 1-second doctor checks.
  Establishes Coordinator first so every other track is spawned by Coordinator.
---

# `agentops-init` - New Project Init, Legacy Refactor & Doctor

Enforces one golden rule across every project type: **establish `[Coordinator]` first; every other track is created, deduplicated, and registered only by `[Coordinator]`.**

Prefer the unified `agentops` CLI (`~/.agent-ops-os/bin/agentops` or `agentops.cmd`). Bundled standalone fallback: `./scripts/bootstrap_project.py`.

Full guide: [PROJECT_LIFECYCLE.md](https://github.com/zhongweiv/agent-ops-os/blob/main/docs/PROJECT_LIFECYCLE.md).

## 1. Pick the Right Preset (Auto-Detected by Default)

- `minimal` (CLI / scripts / libraries / solo tools): `[Coordinator]` + `[Dev]` only.
- `engineering` (Web / Mobile App / Desktop / Game / Backend): core pair + on-demand `debug` / `infra` / `feature` with type-specific QA checklists.
- `full-ops` (Commercial SaaS + growth): adds on-demand `ops` / `seo` / `dist` / `ads` / `mail`.

## 2. Detect Greenfield vs. Legacy (Read-Only)

```sh
agentops refactor --project . --lang en
```

## 3. Greenfield (`init`)

```sh
agentops init --project . --lang en --preset auto --with-design
agentops init --project . --lang en --preset auto --with-design --apply
```

## 4. Legacy (`refactor` - Zero Permanent Deletes)

1. Show the dry-run migration table first (`AGENTS.md` is never overwritten, only appended safely; duplicate chats are archived reversibly, never deleted).
2. Wait for one owner confirmation, then run `--apply` (add `--archive-unmatched` only when approved).
3. Hand back generated `.local/bootstrap-prompts/calibration-*.md` blocks for kept chats.

## 5. Spawn Extra Tracks & Run Health Doctor

```sh
agentops spawn --role debug --project . --lang en --apply
agentops spawn --role feature --feature-name billing-v2 --project . --lang en --apply
agentops doctor --project .
```

**Workspace isolation guard**: `bootstrap_project.py` automatically falls back to offline card mode when targeting a system temp directory or a path unrelated to the active conversation workspace (preventing scripts/tests from mutating live sidebar titles). Pass `--offline` to force offline mode or `--force-live` to override intentionally.

For zero-copy tickets after setup, use [agentops-bus.md](../agentops-bus/SKILL.md).
