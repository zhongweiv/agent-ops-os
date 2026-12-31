# Multi-Track Collaboration & Zero-Copy Ticket Bus

AgentOps OS separates scheduling, coding, triage, and growth into clear tracks so parallel conversations accelerate work instead of colliding.

## Core Principles

1. **Coordinator creates all tracks.** Pin `[Coordinator]` first. Every specialist or feature conversation is created, deduplicated, and registered by `[Coordinator]`.
2. **One active write owner.** Only `[Dev]` modifies the main repository and runs deployments. Multi-day flagship features move to an isolated `git worktree` and feature branch (`[Feature-Short]`).
3. **Audit before acting.** On every handover, `[Dev]` runs `git fetch` and inspects live source, callers, and runtime config before editing. Medium/high-risk work (architecture, DDL, auth, billing, API contracts, major UI) pauses for dual review before implementation.

## Presets Across Project Types

| Preset | Best For | Default Tracks | Quality Bar |
| --- | --- | --- | --- |
| `minimal` | CLI tools, libraries, scripts | `[Coordinator]`, `[Dev]` | Exit codes, `--dry-run`, cross-OS paths, SemVer |
| `engineering` | Web, mobile, desktop, games, APIs | Core pair + on-demand `debug`, `infra`, `feature` | Multi-viewport/theme CLS, safe areas, HiDPI, frame pacing, `-race`/expand-first DDL |
| `full-ops` | Commercial SaaS + active growth | Adds on-demand `ops`, `seo`, `dist`, `ads`, `mail` | Daily stop-loss gates, draft approvals, bounce hygiene |

`agentops init` detects nested repositories inside multi-repo workspaces automatically (scanning one level deep) and picks the matching preset.

## Zero-Copy Ticket Bus (`ticket_bus.py`)

State machine persisted under `.local/bus/REQ-XX.json` (gitignored):

```text
OPEN -> AUDITED -> APPROVED -> DONE -> VERIFIED -> CLOSED
  (any non-closed state may transition to BLOCKED and resume)
```

| Tier | Environment | Transport |
| --- | --- | --- |
| **Tier 1** | Antigravity persistent tracks | Writes `.local/bus/REQ-XX.json` + calls `ANTIGRAVITY_AGENTAPI_EXE` directly with lossless UTF-8 to wake the recipient conversation |
| **Tier 2** | One-shot parallel sprints | Native `/swarm` (shared `@mention` board) or `run_workflow` (typed schema returns) |
| **Tier 3** | Claude Code, Codex, Cursor, Gemini CLI | Reuses `.local/bus/REQ-XX.json` with a 1-line relay (`Read .local/bus/REQ-XX.json`) |

## Dynamic Control-Tower Sync

`agentops send`, `transition`, `reply`, and `close` automatically locate your ledger heading inside `.local/control-tower.md` semantically (`Request Ledger`, `Ticket Bus`, `REQ-XX`, or Chinese equivalent) and match the table's exact column count (5-column or 6-column tables). Other sections (such as Ads, SEO, or Ops progress) are never touched.

Custom ticket IDs and safe slugs such as `REQ-A31` or `retry-backoff-fix` are supported via `--id`; omitting `--id` auto-increments numeric IDs (`REQ-01`, `REQ-02`, ...). Use `--body-file` / `--summary-file` for multiline UTF-8 payloads without shell quoting issues, and pass `--from <self> --to <requester>` to `reply` for ad-hoc receipts on tasks not opened via `send`.

## Complete Loop Example

```sh
# 1. Coordinator dispatches work (UTF-8 body file avoids quoting issues)
agentops send --project . --from coordinator --to dev \
  --title "Fix webhook timeout" --mode plan-only \
  --body-file ./ticket.md

# 2. Dev finds a contract risk and pauses for approval
agentops transition --project . --id REQ-01 --state AUDITED \
  --note "Mobile client still parses legacy status field."

# 3. Coordinator approves the revised plan
agentops transition --project . --id REQ-01 --state APPROVED \
  --note "Approved dual-field rollout plan."

# 4. Dev finishes and emits an evidence-backed receipt
agentops reply --project . --id REQ-01 --status DONE \
  --sha abc1234 --tests "pytest 24/24" --summary-file ./receipt.md

# 5. Coordinator verifies and closes
agentops close --project . --id REQ-01 --note "Diff and tests verified."
```

!!! warning "Safety gates still apply"
    Direct wake-up messages never bypass human approval for destructive operations, external sends, payments, or unapproved permissions.
