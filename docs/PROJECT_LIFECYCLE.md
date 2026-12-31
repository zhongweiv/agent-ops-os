# Project Lifecycle: Greenfield Init & Legacy Refactor

[English](./PROJECT_LIFECYCLE.md) | [简体中文](./PROJECT_LIFECYCLE.zh-CN.md)

AgentOps OS enforces one simple rule so teams never lose control of parallel AI chats:

> **Start with `[Coordinator]`. Every other track conversation is created, deduplicated, and registered by `[Coordinator]`.**

## 1. Workflow Overview

```mermaid
flowchart TD
    A["Open Any Project"] --> B{"Greenfield or Legacy?"}
    B -->|"New / Empty"| C["bootstrap_project.py init"]
    C --> D["Promote & pin Coordinator"]
    D --> E["Coordinator spawns & pins Dev (6-element prompt)"]
    E --> F["Write AGENTS.md, .gitignore (.local/), control-tower.md"]

    B -->|"Existing Code / Chats"| G["bootstrap_project.py refactor (Dry-Run Table)"]
    G --> H{"Owner Approves Plan?"}
    H -->|"Yes"| I["Non-destructive AGENTS.md append + Rename/Pin + Reversible Archive"]
    I --> J["Emit calibration prompts for kept legacy chats"]

    F --> K["Coordinator spawns specialist / feature tracks on demand (spawn)"]
    J --> K
```

## 2. One-Sentence Triggers (Recommended)

After installing AgentOps OS, just open your first chat in any project and say:

- **New project**: `"Initialize this project with AgentOps OS (make this chat Coordinator and spawn Dev)."`
- **Legacy project**: `"Audit and refactor this legacy project's chats and roles into AgentOps OS without deleting anything."`
- **Add a track later** (from `[Coordinator]` only): `"Spawn a [Debug] track and register it in the control tower."`

The `agentops-init` skill runs `scripts/bootstrap_project.py` safely (read-only preview first for legacy repos).

## 3. Direct CLI Commands

### Greenfield Project

```sh
# Dry-run preview (zero writes)
python ~/.agent-ops-os/repo/scripts/bootstrap_project.py init --project . --lang en --with-design

# Apply: writes rules, promotes Coordinator, spawns Dev, wires control tower
python ~/.agent-ops-os/repo/scripts/bootstrap_project.py init --project . --lang en --with-design --apply
```

### Legacy Project Refactor (Zero Permanent Deletes)

```sh
# Step 1: Read-only audit table of existing files and active conversations
python ~/.agent-ops-os/repo/scripts/bootstrap_project.py refactor --project . --lang en

# Step 2: Apply after reviewing (add --archive-unmatched only if explicitly wanted)
python ~/.agent-ops-os/repo/scripts/bootstrap_project.py refactor --project . --lang en --apply
```

What `refactor --apply` guarantees:
- **Never overwrites** an existing `AGENTS.md` (only appends a short governance section if missing).
- **Never calls `DeleteConversation`** (duplicates or approved unmatched chats are archived reversibly).
- **Never loses context**: generates `.local/bootstrap-prompts/calibration-*.md` so each kept legacy chat transitions cleanly into its new scope and ledger.
- **Rebuilds `.local/control-tower.md`** with real clickable `conversation://` links on Antigravity.

### Coordinator-Only Track Spawning

```sh
python ~/.agent-ops-os/repo/scripts/bootstrap_project.py spawn --role debug --project . --lang en --apply
python ~/.agent-ops-os/repo/scripts/bootstrap_project.py spawn --role feature --feature-name billing-v2 --project . --lang en --apply
```

Duplicate active roles are automatically blocked (`feature` deduplicates by `--feature-name`).

## 4. Client Compatibility

- **Antigravity**: Full native automation via local `ConversationService` (list, rename, pin, reversibly archive, create with 6-element prompt, and register `conversation://` links).
- **Claude Code / OpenAI Codex CLI / Cursor / Gemini CLI / Windsurf / Copilot / Cline / OpenCode**: Generates the exact same workspace files plus ready-to-paste starter & calibration prompt cards under `.local/bootstrap-prompts/`.
