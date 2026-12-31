# Self-Sovereign Evolution Guide

[English](./SELF_EVOLUTION.md) | [简体中文](./SELF_EVOLUTION.zh-CN.md)

Every developer works differently. AgentOps OS lets you run your **own weekly local evolution loop** so your AI rules adapt to your habits, repositories, and tooling **without waiting for or depending on upstream maintainer updates**.

## 1. Dual-Track Isolation (Zero Overwrite Guarantee)

AgentOps OS separates rules into two clean tracks:

- **Upstream Public Baseline** (`~/.agent-ops-os/repo/`): Shared engineering axioms, 12-gate dual review, zero-downtime ops, and anonymized lessons updated via `install.sh update` / `install.ps1 -Action update`.
- **Personal Habit Overlay** (`~/.agent-ops-os/local-rules/`):
  - `personal-rules.md` - your personal reporting style, review rigor, test ordering, and tooling preferences.
  - `evolution-local.md` - project- or machine-specific lessons you never want pushed to a public repo.
  - `~/.agent-ops-os/profile.json` - your custom regex signals, extra log paths, recurrence thresholds, and redaction terms.

Running `install update` **never overwrites** `profile.json`, `personal-rules.md`, or `evolution-local.md`.

## 2. 10-Second Setup

Initialize your personal profile and local overlay files:

```sh
python scripts/mine_evolution.py --init-profile
```

Preview what the miner finds across your local Antigravity, Claude Code, and Codex logs (strictly read-only and redacted):

```sh
python scripts/mine_evolution.py --dry-run
```

Write your first private weekly candidate report under `~/.agent-ops-os/reports/`:

```sh
python scripts/mine_evolution.py
```

## 3. Customize `~/.agent-ops-os/profile.json`

Edit your generated profile (modeled after [`templates/evolution-profile.example.json`](../templates/evolution-profile.example.json)):

- `since_days`: how far back to inspect files on the very first run (subsequent runs are incremental by byte offset).
- `min_distinct_conversations`: recurrence threshold before flagging a category as `HIGH` (default `2`).
- `include_builtin_patterns`: set `false` if you only want your own custom signals.
- `extra_log_paths`: additional `.jsonl` files or directories from custom agent runners.
- `custom_signal_patterns`: add custom regex rules (for example, naming conventions, linter gripes, or preferred frameworks).
- `custom_redactions`: add internal codenames or domains to scrub locally before reports touch disk.

## 4. Enable Weekly Local Automation (4 Platforms)

`scripts/setup_evolution.py` generates a **local-only** schedule targeting `~/.agent-ops-os/local-rules/` (it never edits or pushes any upstream Git repo).

Preview any target safely with `--dry-run` first:

```sh
# Antigravity (creates automation DISABLED; enable manually in Automations dashboard)
python scripts/setup_evolution.py --client antigravity --lang en --tz America/New_York --day sun --hour 22

# Windows Task Scheduler (writes PowerShell runner + prints schtasks command; add --apply to register)
python scripts/setup_evolution.py --client windows-task --day sun --hour 22

# macOS launchd (writes plist to ~/Library/LaunchAgents/; add --apply to bootstrap)
python scripts/setup_evolution.py --client macos-launchd --day sun --hour 22

# Linux cron (writes .cron snippet; add --apply to install in your crontab)
python scripts/setup_evolution.py --client linux-cron --tz UTC --day sun --hour 22
```

You can also pass `--with-evolution` to `install.sh` or `-WithEvolution` to `install.ps1` during installation.

## 5. How Each Client Loads `personal-rules.md`

| Client | Recommended Reference |
| --- | --- |
| **Antigravity** | Place a short pointer rule or copy key lines into `~/.gemini/config/rules/` (watch total `always_on < 16 KB`). |
| **Claude Code** | Import `@~/.agent-ops-os/local-rules/personal-rules.md` inside your personal `~/.claude/CLAUDE.md`. |
| **OpenAI Codex CLI** | Reference `~/.agent-ops-os/local-rules/personal-rules.md` from `~/.codex/AGENTS.md`. |
| **Cursor** | Copy or symlink reviewed entries into a personal `.cursor/rules/99-personal.mdc` (`alwaysApply: true`). |
| **Gemini CLI** | Reference `~/.agent-ops-os/local-rules/personal-rules.md` from `~/.gemini/GEMINI.md`. |
| **Universal (Windsurf / Copilot / Cline / OpenCode)** | Append a short link or distilled bullets to your local repo rules file (keep private rules gitignored). |

## 6. Contributing Universal Patterns Upstream (Optional)

If a lesson in your `evolution-local.md` helps teams across many projects, strip all private names/paths/keys and submit a PR or issue following [`CONTRIBUTING.md`](../CONTRIBUTING.md). Every PR must pass all checks in `python scripts/validate.py --check-adapters`.
