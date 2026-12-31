# Self-Sovereign Evolution Engine

Your coding preferences, review strictness, and toolchain differ from everyone else's. AgentOps OS ships a **local-only weekly evolution loop** so your rules continuously improve from your own sessions without waiting on upstream releases.

## Dual-Track Guarantee

- **Upstream baseline (`~/.agent-ops-os/repo/`)** updates cleanly with `agentops update`.
- **Personal overlay (`~/.agent-ops-os/local-rules/`)** holds `personal-rules.md`, `evolution-local.md`, and `profile.json` and is **never overwritten** by updates or normal uninstalls.

## Quick Setup

```sh
# 1. Create profile.json, personal-rules.md, and evolution-local.md safely
agentops evolve --init-profile

# 2. Preview redacted candidate signals without writing state or reports
agentops evolve --dry-run

# 3. Write your weekly redacted report under ~/.agent-ops-os/reports/
agentops evolve
```

## Supported Log Formats & Privacy

`mine_evolution.py` runs strictly offline, streams files line-by-line with a bounded **32 MB tail window** (safe on multi-GB logs), ignores initialization template noise, and scrubs emails, URLs, home paths, secret tokens, IPv4 addresses, and custom regex patterns before saving reports.

- **Antigravity**: extracts `<USER_REQUEST>` envelopes from `transcript.jsonl`.
- **OpenAI Codex CLI**: parses nested `payload.role == "user"` messages under `~/.codex/sessions/`.
- **Claude Code**: parses `user` entries under `~/.claude/projects/`.
- **Custom logs**: add any `.jsonl` files or directories via `extra_log_paths` in `~/.agent-ops-os/profile.json`.

## Weekly Automation (4 Platforms)

```sh
# Antigravity (defaults to --reuse-conversation so sidebars stay tidy)
agentops schedule --client antigravity --lang en --tz America/New_York --day sun --hour 22

# Windows Task Scheduler (add --apply to register immediately)
agentops schedule --client windows-task --day sun --hour 22

# macOS launchd (add --apply to bootstrap)
agentops schedule --client macos-launchd --day sun --hour 22

# Linux cron (add --apply to install into crontab)
agentops schedule --client linux-cron --tz UTC --day sun --hour 22
```

!!! note "Upstream never touched"
    Scheduled evolution jobs only read local logs and draft updates under `~/.agent-ops-os/local-rules/`. They never modify or push any Git repository.
