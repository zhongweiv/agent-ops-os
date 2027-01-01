---
name: agentops-bus
description: >-
  Zero-copy cross-track ticket state machine (`REQ-XX.json`) with automatic
  Antigravity `agentapi send-message` delivery and deterministic closure checks.
  Use when sending work to another track, emitting return receipts, checking
  unclosed tickets, or switching from manual copy-paste prompts.
---

# `agentops-bus` - Zero-Copy Cross-Track Ticket Bus

Replaces copy-pasting long handover prompts with a local persisted state machine under `<project>/.local/bus/REQ-XX.json` (`OPEN -> AUDITED -> APPROVED -> DONE -> VERIFIED -> CLOSED`, or `BLOCKED`), synced automatically with `.local/control-tower.md`.

Prefer the unified `agentops` CLI (`~/.agent-ops-os/bin/agentops` or `agentops.cmd`). Bundled standalone fallback: `./scripts/ticket_bus.py`.

## 1. Three Transport Tiers

1. **Antigravity persistent tracks (default zero-copy)**: `ticket_bus.py send` / `transition` / `reply` automatically invokes `agentapi send-message` to wake the target track conversation directly (permission gates still prompt the user on sensitive actions).
2. **One-shot parallel sprints**: Prefer native `/swarm` (shared `@mention` board) or `run_workflow` (typed schema returns) when no persistent track is needed.
3. **Cross-IDE fallback (Claude Code / Codex / Cursor / Gemini CLI)**: Reuse the same `.local/bus/REQ-XX.json` file; paste only the 1-line relay printed by `ticket_bus.py` (prefer `agentops show --id REQ-XX` since IDE `read_file` tools often ignore gitignored `.local/`).

## 2. Core Commands

```sh
# Create ticket with UTF-8 body file (avoids shell quoting), sync control tower, auto-push via native agentapi
agentops send --project . --from coordinator --to dev \
  --title "Fix retry backoff" --mode commit-push --body-file ./ticket.md

# Assignee pauses on risk/flaw
agentops transition --project . --id REQ-02 --state AUDITED --note "Found P1 caller mismatch"

# Assignee emits receipt (for ad-hoc tickets not opened via `send`, pass --from <self> --to <requester>)
agentops reply --project . --id retry-backoff-fix --from dev --to coordinator \
  --status DONE --sha abc1234 --tests "pytest 12/12" --summary-file ./receipt.md

# Read full ticket details (works even when IDE read_file skips gitignored .local/)
agentops show --project . --id REQ-01

# Sender verifies and closes
agentops close --project . --id retry-backoff-fix --note "Diff and live check passed"

# Re-push tickets marked pending_relay (e.g. written by isolated scheduled automations)
agentops relay --project .

# Deterministic closure audit (scans all *.json tickets, never guess from chat history)
agentops status --project . --open-only --stale-hours 24
```

See [copyable-prompts-codeblock](../copyable-prompts-codeblock/SKILL.md) for manual fallback formatting when a recipient has no conversation ID.
