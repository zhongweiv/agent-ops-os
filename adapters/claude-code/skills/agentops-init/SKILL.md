---
name: agentops-init
description: >-
  One-command initialization for new projects and non-destructive conversation/role
  refactoring for legacy projects. Establishes Coordinator first so every other
  track is created and governed by Coordinator. Trigger when the user says
  "/agentops-init", "initialize this project with AgentOps OS", "set up Coordinator
  and Dev tracks", "refactor my existing project chats/roles", or "spawn a new
  specialist track".
---

# `agentops-init` - New Project Bootstrap & Legacy Refactor

Enforces one non-negotiable rule across every project: **establish `[Coordinator]` first; every other track conversation is spawned only by `[Coordinator]`.**

Full guide: [PROJECT_LIFECYCLE.md](https://github.com/zhongweiv/agent-ops-os/blob/main/docs/PROJECT_LIFECYCLE.md).

## 1. Detect Greenfield vs. Legacy First (Read-Only)

Run the read-only audit before creating or renaming anything:

```sh
python ~/.agent-ops-os/repo/scripts/bootstrap_project.py refactor --project . --lang en
```

- **Greenfield project** (no `AGENTS.md`, no `.local/control-tower.md`, 0-1 chats): switch to `init`.
- **Legacy project** (existing rules, code, or multiple conversations): stay on `refactor`.

## 2. Greenfield Project (`init`)

1. Preview first (zero writes):
   ```sh
   python ~/.agent-ops-os/repo/scripts/bootstrap_project.py init --project . --lang en --with-design
   ```
2. Apply after checking the plan:
   ```sh
   python ~/.agent-ops-os/repo/scripts/bootstrap_project.py init --project . --lang en --with-design --apply
   ```
   - Updates `.gitignore` (adds `.local/`), creates `AGENTS.md`, optional `DESIGN.md`, `.local/control-tower.md`, and `.local/evolution-local.md`.
   - On Antigravity, promotes & pins the current chat as `[Coordinator]`, spawns & pins `[Dev]` with a 6-element starter prompt, and records both `conversation://` links in `.local/control-tower.md`.
   - On other clients (Claude Code / Codex / Cursor / Gemini CLI / Universal), writes copy-paste starter cards under `.local/bootstrap-prompts/`.

## 3. Legacy Project (`refactor` - Zero Permanent Deletes)

1. Present the read-only dry-run migration table to the user first:
   - Which existing docs are preserved or appended non-destructively (`AGENTS.md` is never overwritten).
   - Which existing chats will be promoted, renamed, pinned, kept for review, or **reversibly archived** (duplicates only, or unmatched only with explicit approval).
   - Which missing core tracks (`[Coordinator]` / `[Dev]`) will be created.
2. **Wait for one explicit confirmation**, then run with `--apply`:
   ```sh
   python ~/.agent-ops-os/repo/scripts/bootstrap_project.py refactor --project . --lang en --apply
   ```
   Add `--archive-unmatched` only when the user explicitly approved archiving unmatched legacy chats.
3. Deliver the generated `.local/bootstrap-prompts/calibration-*.md` blocks so kept legacy chats adopt their new scope cleanly without losing history. Never permanently delete any conversation.

## 4. Spawning Additional Tracks (Coordinator Only)

Only `[Coordinator]` creates extra tracks when split criteria are met (`debug`, `ops`, `seo`, `dist`, `ads`, `mail`, `infra`, or isolated `feature`):

```sh
python ~/.agent-ops-os/repo/scripts/bootstrap_project.py spawn --role debug --project . --lang en --apply
python ~/.agent-ops-os/repo/scripts/bootstrap_project.py spawn --role feature --feature-name billing-v2 --project . --lang en --apply
```

Follow [copyable-prompts-codeblock.md](../copyable-prompts-codeblock/SKILL.md) for all subsequent cross-track tickets and return receipts.
