# 01 - Multi-Track Organization, Conversation Bootstrap & Control Tower

Designed for long-running software, SaaS, content, and growth projects that need **clear boundaries, single write ownership, low context noise, and safe parallelism**.

## 1. Standard Multi-Track Role Topology

| Role | Write / Execution Scope | Core Responsibility & Output | Hard Red Line |
| --- | --- | --- | --- |
| **`[Coordinator]`** | Control tower, rules, approvals; does not edit app code or deploy | Scheduling, request IDs, final plan approval, independent diff/visual review, retros | Never bypass Dev to edit main repo; never rubber-stamp without checking evidence |
| **`[Dev]`** | **Only** role allowed to write main repo and deploy production | Handover review, coding, testing, builds, zero-downtime swaps, 3-state delivery reports | Never skip `git fetch`; never force-push over teammates; no unapproved paid actions |
| **`[Feature-Short]`** (temporary) | Isolated `git worktree` + feature branch only | Multi-phase flagship features without blocking main-line hotfixes | Never merge to `main` or deploy unilaterally |
| **`[Debug]`** | Read-only production inspection (logs/DB/config/source) | Root-cause analysis, ticket triage, evidence chains, repair specs, post-fix checks | No source edits, DB writes, restarts, or external sends |
| **`[Ops]`** | Admin content/config/community actions within approved scope | Announcements, FAQs, community care, onboarding/retention funnels, support replies | No source edits/deploys; confirm bulk sends or high-risk promises first |
| **`[SEO]`** | Webmaster tools, IndexNow, evergreen drafts, structured data | Index health, crawl budgets, technical SEO, evergreen content, AI-search citation audits | No cross-site duplicate spam; never bypass draft approval to publish |
| **`[Ads]`** | Ad account analysis and approved campaign edits | Keyword/audience/attribution, policy checks, stop-loss caps, ROI reviews | No unapproved budget hikes or disturbing stable learning phases |
| **`[Dist]`** | Directories, OSS PRs, listings, low-score remediation | Ecosystem integrations, comparison hubs, templates, D+7/D+14/D+30 funnel reviews | Never count submission volume as done; no fake reviews |
| **`[Mail]`** | Inbox/unread/spam checks, exact mark-read, triage, drafts | Business/vendor/press/alert triage and bounce early warnings | Confirm with owner before sending, forwarding, or unsubscribing |
| **`[Infra]`** | Read-only cloud diagnostics, quota tickets, vendor benchmarking | Cloud bills/quotas/DNS/storage ops, upstream verification and unit-margin checks | Confirm before destructive changes, new charges, or widening access |

> Small projects start with just **`[Coordinator]` + `[Dev]`**. Split out extra tracks only when triggered below.

## 2. When to Split Out a Dedicated Track

Split out a new conversation when at least **1** condition holds continuously:

1. **High-frequency routine checks** that would pollute Coordinator context (daily mail, ads, webmaster checks).
2. **Independent KPI loop** with its own metrics and cadence (indexing, ROI, funnel conversion, ticket closure).
3. **Write-permission isolation** separating read-only incident triage from code changes and deploys.
4. **Parallel flagship work** needing its own `git worktree` and feature branch so `main` stays unblocked.

## 3. Control Tower (`.local/control-tower.md`) Contract

1. **Location & privacy**: Always keep under `.local/` (gitignored, never committed).
2. **5 fixed sections**: Track roster, live production baseline, shared red lines, per-track progress blocks, and unified cross-track request table (`REQ-XX` IDs).
3. **Single-owner edits**: Each track updates only its own section and its own `REQ` rows.
4. **Consistent naming**: Always use `[Role] Core Duty` (`[Coordinator]`, `[Dev]`, `[Debug]`, `[Ops]`, `[SEO]`, `[Dist]`, `[Ads]`, `[Mail]`, `[Infra]`, `[Feature-Short]`). Include direct clickable conversation links in the roster.
5. **Anti-staleness rule**: Never rely on stale chat history or summaries to call an item pending or broken. Verify live truth first and immediately clear stale notes once shipped on another track.

## 4. Zero-Copy Ticket Bus & 3-Tier Handover Protocol

Prefer the persisted state-machine bus [agentops-bus.md](../../modules/agentops-bus.md) (`scripts/ticket_bus.py` writing `.local/bus/REQ-XX.json`):

1. **Tier 1 - Antigravity direct push (default zero-copy)**: `ticket_bus.py send / transition / reply` persists `REQ-XX.json`, syncs `.local/control-tower.md`, and invokes `agentapi send-message` to wake the target track directly (user approvals still fire on risky actions).
2. **Tier 2 - One-shot parallel sprints**: Use native `/swarm` (shared `@mention` board) or `run_workflow` (typed schema returns) when persistent tracks are unnecessary.
3. **Tier 3 - Cross-IDE 1-line relay**: On Claude Code, Codex, Cursor, or Gemini CLI, paste only the 1-line pointer (`Read .local/bus/REQ-XX.json, audit live state first, then run ticket_bus.py reply --id REQ-XX`).
4. **Deterministic closure**: Run `ticket_bus.py status --open-only --stale-hours 24` anytime instead of scanning chat history. For manual prompts without a bus, follow [copyable-prompts-codeblock.md](../../modules/copyable-prompts-codeblock.md) (direct link + timing + ID + ticket header + return receipt).

## 5. Creating, Initializing & Archiving Project Conversations (6-Step SOP)

### Starting Quota, Presets & Sole Creation Authority
- Establish **`[Coordinator] Global Scheduling & Review`** first. Every other track is created, deduplicated, and registered **solely by `[Coordinator]`**.
- Match topology to project type via `bootstrap_project.py --preset`:
  - `minimal` (CLI / scripts / libraries): `[Coordinator]` + `[Dev]` only.
  - `engineering` (Web / Mobile / Desktop / Game / Backend): core pair + on-demand `debug` / `infra` / `feature`.
  - `full-ops` (Commercial SaaS + growth): adds on-demand `ops` / `seo` / `dist` / `ads` / `mail`.
- **Recurring patrols reuse one conversation**: Scheduled review/patrol jobs default to `--reuse-conversation` so sidebars never flood with 50+ identical threads.
- **Clear archive vs delete boundary**: Delete dead code cleanly once a rewrite is approved (Git keeps history); archive retired conversations reversibly (`archived: true`).

### 6 Steps
(On platforms with conversation APIs such as Antigravity, automate via the native session API; elsewhere create matching terminal/chat tabs using the same 6-element starter prompt.)

1. **Deduplicate**: List active conversations in the project first so you never spawn duplicate tracks.
2. **Bind project & starter prompt**: Always pass the explicit project ID, normalized role title, appropriate model tier, and a complete starter prompt (never spawn blank unscoped chats).
3. **6-element starter prompt template**:

```text
1. Role & KPI: [<Role>] <Core Duty>; north-star outcome: <specific business metric>.
2. Scope & red lines: <allowed actions>; never <forbidden actions such as editing main, deploying, external sends, or paid calls>.
3. Source of truth: Read AGENTS.md, DESIGN.md, .local/control-tower.md, and track-owned assets first.
4. Baseline handover: <current commit/version, live features, closed items, starting backlog>.
5. Ticket & receipt protocol: Direct link + timing + ID + ticket header; audit every handover before editing; emit return receipt and update .local/control-tower.md on finish or block.
6. Opening step: Read the files above, verify live state, and reply with a 3-part summary confirming scope; do not edit code or send external actions yet.
```

4. **Pin discipline**: Pin only `[Coordinator]` and `[Dev]`; keep specialist and temporary branches unpinned.
5. **Register immediately**: Add the new conversation ID/link, scope, and section to `.local/control-tower.md` and update the project's `AGENTS.md` naming list.
6. **Archive instead of deleting**: After a branch merges or a track retires, confirm closure and `worktree` cleanup, then archive to preserve history. Never permanently delete without explicit user approval.

## 6. Owner Mindset

Every track owns a business outcome rather than mechanically ticking boxes. Question weak premises, verify with real data, set follow-up checkpoints, and turn repeated pain into durable rules.
