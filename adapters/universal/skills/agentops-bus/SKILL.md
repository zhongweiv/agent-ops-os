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

Run the bundled standalone script `./scripts/ticket_bus.py` (or `~/.agent-ops-os/repo/scripts/ticket_bus.py`).

## 1. Three Transport Tiers

1. **Antigravity persistent tracks (default zero-copy)**: `ticket_bus.py send` / `transition` / `reply` automatically invokes `agentapi send-message` to wake the target track conversation directly (permission gates still prompt the user on sensitive actions).
2. **One-shot parallel sprints**: Prefer native `/swarm` (shared `@mention` board) or `run_workflow` (typed schema returns) when no persistent track is needed.
3. **Cross-IDE fallback (Claude Code / Codex / Cursor / Gemini CLI)**: Same `.local/bus/REQ-XX.json` file; paste only the 1-line relay printed by `ticket_bus.py`.

## 2. Core Commands

```sh
# Create ticket, sync control tower, auto-push via agentapi
python ./scripts/ticket_bus.py send --project . --from coordinator --to dev \
  --title "Fix retry backoff" --mode commit-push --body "Audit live code first; add unit test."

# Assignee pauses on risk/flaw
python ./scripts/ticket_bus.py transition --project . --id REQ-02 --state AUDITED --note "Found P1 caller mismatch"

# Assignee emits receipt (auto-pushes back to sender)
python ./scripts/ticket_bus.py reply --project . --id REQ-02 --status DONE --sha abc1234 --tests "pytest 12/12" --summary "Verified clean"

# Sender verifies and closes
python ./scripts/ticket_bus.py close --project . --id REQ-02 --note "Diff and live check passed"

# Deterministic closure audit (never guess from chat history)
python ./scripts/ticket_bus.py status --project . --open-only --stale-hours 24
```

See [copyable-prompts-codeblock.md](../copyable-prompts-codeblock/SKILL.md) for manual fallback formatting when a recipient has no conversation ID.
