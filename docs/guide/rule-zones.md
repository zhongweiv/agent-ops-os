# 4-Zone Physical Rule Isolation

Most agent setups break once global rules, personal habits, team standards, and local runtime state all get pasted into a single `AGENTS.md`. AgentOps OS isolates them into four separate directories with explicit precedence.

## Directory Contract

| Zone | Path | Owner | Committed to Git? | Precedence |
| --- | --- | --- | --- | --- |
| **Zone 1 - Global OS** | `~/.agent-ops-os/repo/` (compiled into plugins / managed blocks) | Upstream `AgentOps OS` | No | **1 (baseline)** |
| **Zone 2 - Personal Overlay** | `~/.agent-ops-os/local-rules/` (`personal-rules.md`, `evolution-local.md`, `profile.json`) | Individual developer | No | **2** |
| **Zone 3 - Project Team Rules** | `<project>/.agentops/rules/project-rules.md` + thin `AGENTS.md` + `DESIGN.md` | Project team | **Yes** | **3** |
| **Zone 4 - Local Runtime State** | `<project>/.local/` (`control-tower.md`, `bus/REQ-XX.json`, `overrides.md`, `evolution-local.md`) | Local machine | **Never** | **4 (highest)** |

```text
~/.agent-ops-os/
  bin/agentops(.cmd)             # Unified CLI launcher
  repo/                          # Zone 1 - Upstream Global OS
  local-rules/                   # Zone 2 - Never overwritten on update
    personal-rules.md
    evolution-local.md
    profile.json

<your-project>/
  AGENTS.md                      # Zone 3 - Thin index (< 12 KB)
  DESIGN.md                      # Zone 3 - UI tokens & theme invariants
  .agentops/rules/
    project-rules.md             # Zone 3 - Team-shared custom rules
  .local/                        # Zone 4 - Gitignored runtime state
    control-tower.md
    bus/REQ-XX.json
    overrides.md
    bootstrap-prompts/
```

## Non-Negotiable Safety Floor

Higher zones may refine style, tooling, branching, and review strictness, but **cannot weaken core safety floors**:

- Never leak secrets, private keys, personal emails, or internal credentials.
- Confirm destructive ops, paid calls, external posts/messages, and permission expansions.
- Archive duplicate conversations reversibly instead of permanently deleting them.
- Keep `.local/` out of Git.

## Automated Conflict Detection (`agentops doctor`)

Run `agentops doctor --project .` anytime rules feel inconsistent. It checks:

1. `.local/` ignored by `.gitignore` and zero tracked files under `.local/` (multi-repo roots outside nested Git repos are handled gracefully).
2. `AGENTS.md` governance link present and `< 12 KB` without duplicated global OS sections.
3. Cross-zone conflicts: mutually exclusive branch policies (`main-only` vs `no-direct-main`), deploy conflicts (`zero-downtime` vs container recreate), and safety-floor overrides (`skip dual review`, `allow force-push`, committing `.env`).
4. Open tickets remaining under `.local/bus/`.
5. Active conversation deduplication and pinned quota (`<= 2`) when connected to Antigravity `ConversationService`.
