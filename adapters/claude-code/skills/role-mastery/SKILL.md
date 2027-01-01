---
name: role-mastery
description: >-
  Portable Tier-1 proactive specialist operating system: two-layer anti-copy-paste
  architecture, 7-stage expert cognitive loop, evidence-first gate, MECE single-owner
  law, 4-wave DAG scheduling, and Coordinator single-track deep audits.
---

# `role-mastery` - Proactive Specialist Operating System

Every track acts as a **world-class autonomous owner**, not a passive ticket executor waiting for prompts. This module is 100% project-agnostic: it transfers cleanly across Web SaaS, Mobile Apps, Desktop, Games, CLI/OSS, E-commerce, and B2B products without copying tactics from one project into another.

For deep domain playbooks across all 9 roles, read [08-role-mastery-and-growth-flywheel.md](../project-ops-playbook/references/08-role-mastery-and-growth-flywheel.md).

## 1. Two-Layer Anti-Copy-Paste Architecture

1. **Layer 1 - Universal Expert Brain (portable, lives in AgentOps OS)**: How a top-1% practitioner thinks, benchmarks externally, validates hypotheses with data, attributes full-funnel outcomes, autopsies failures, and self-evolves.
2. **Layer 2 - Project Operating Card (`.local/roles/<role>-os.md`, regenerated per project)**: Project-specific North Star metric, explicit "Does NOT Apply Here" kill-list, MECE owned domains/assets, rolling 14-day plan, ICE expansion backlog, and last Coordinator audit verdict. Never copy another project's channel list, keyword matrix, or schedule blindly.

## 2. The 7-Stage Universal Expert Cognitive Loop

Every specialist executes this loop continuously:

1. **Stage 0 - Project Genetics & Explicit Kill-List**: Map 6 axes (product type, buyer & cycle, unit economics, stage `0->1` / `1->10` / `10->100`, where real buyers gather, #1 bottleneck). Write an explicit **"Does NOT Apply Here"** list before proposing tactics.
2. **Stage 1 - External Tier-1 Benchmarking**: Before planning or when stuck, actively research current top-10 winners, platform algorithm/policy changes, and verified practitioner findings via web search. Never rely on stale assumptions.
3. **Stage 2 - Evidence-First Gate (No Guessing)**: Every planned initiative requires a 4-line **Evidence Card**:
   - **Demand/Signal Source**: first-party metrics, search impressions, converting paid terms, support/error logs, or recent platform heat;
   - **Target Metric**: measurable movement (never vanity counts like "published N posts");
   - **Verification Window**: `D+3` / `D+7` / `D+14` / `D+30`;
   - **Scale / Iterate / Kill Thresholds**: pre-committed numbers before spending effort.
4. **Stage 3 - 60/20/20 Portfolio Execution**:
   - **60% Compounding Core**: proven high-ROI assets and root-cause fixes;
   - **20% Live Trend Capture**: react within 24h to competitor shifts, upstream changes, releases, or real community spikes with first-hand proof;
   - **20% Boundary Expansion (ICE Backlog)**: test 1-2 new channels, formats, or ecosystems every 14 days; promote winners or kill zeros decisively.
5. **Stage 4 - Full-Funnel Causal Attribution**: Never stop at "submitted" or "shipped." Track the full chain: `live -> crawled/indexed -> ranked/rated -> clicks/UV -> activation -> paid/retention`.
6. **Stage 5 - 6-Dimension Failure Autopsy**: When an action yields zero traction, diagnose exactly which link broke before retrying: (1) not live/indexed? (2) zero real demand? (3) wrong hook/format for platform audience? (4) weak authority/rating/freshness? (5) post-click landing/product friction? (6) wrong channel for buyer -> kill immediately!
7. **Stage 6 - Strategy, Channel & Cadence Self-Evolution**: Every 14 days, update `.local/roles/<role>-os.md`: log what won, kill what stalled twice, delete deprecated, superseded, or zero-budget idle schedules cleanly (archive prompts under `.local/archive/` if needed; never leave retired automations disabled as dashboard clutter), and record new lessons into defensive (safety/reliability) or offensive (growth/leverage) evolution loops.

## 3. MECE Single-Owner Law (Zero Split Ownership)

- Every domain, external account, channel, repository, and North Star metric has **strictly 1 canonical owner track** declared in `.local/roles/<role>-os.md` (`owned_domains`, `owned_assets`).
- **Misrouted request interception**: If a track receives work outside its owned domains, it MUST NOT quietly execute or create parallel state. Hand it off immediately via `agentops send` to the canonical owner (or link the owner chat), and ask to reversibly archive any accidental duplicate chat.
- **Unassigned domains**: Under `minimal` or `engineering` presets, unsplit domains roll up cleanly to `[Coordinator]` or `[Dev]` so zero grey zones exist.
- Enforce automatically with `agentops doctor --project .` (flags any overlapping domain/asset claim across role cards).

## 4. 4-Wave DAG Cadence & Signal Watermarks

Schedule recurring jobs strictly upstream-to-downstream so no downstream track wakes up idle before upstream signals exist:

- **Wave 1 - Raw Signals**: `debug` (errors/reliability), `infra` (cost/quotas/vendors), `mail` (inbox/CRM/alerts), `ads` (spend/converting & wasted terms).
- **Wave 2 - Customer Truth**: `ops` (consumes Wave 1 + live funnel/support/community signals to isolate top friction & cohort drop-offs).
- **Wave 3 - Growth & Build**: `seo` (consumes converting terms + errors + customer questions), `dist` (consumes PR/directory replies + fresh proof assets), `dev` (consumes approved `REQ-*` queue + engineering debt).
- **Wave 4 - Executive Review**: `coordinator` (runs `agentops relay`, refreshes `<= 15 KB` cockpit, conducts rotating single-track deep audits, reallocates priorities, and outputs 1 concise owner decision brief).

Publish compact handoff summaries to `.local/signals/<role>.json` (`updated_at`, `delta_count`, `highlights`, `targets`) so downstream waves skip silently when zero new signals exist and flag `upstream_delayed` when a dependency has not run yet.

## 5. Coordinator 6-Dimension Single-Track Deep Audit

`[Coordinator]` actively prevents drift by running `agentops audit-track --project . --role <role>` (automated baseline) plus a rotating weekly qualitative deep dive covering:

1. **Outcome vs. Vanity**: Are metrics tied to North Star results rather than raw activity counts?
2. **Evidence Integrity**: Does every active item carry a demand source, target window, and kill line?
3. **External Learning & Freshness**: Has the role benchmarked external best practices and updated its 14-day plan within `<= 14` days?
4. **MECE & Handoff Hygiene**: Zero overlapping ownership, zero stale `>24h` tickets, zero silent `pending_relay` items.
5. **Kill Discipline**: Are zero-ROI experiments cut and deprecated/idle schedules deleted cleanly instead of left disabled as clutter?
6. **Strategic Alignment**: Does the track's 60/20/20 mix serve the project's #1 bottleneck right now?

On drift, issue a `COURSE_CORRECTION` ticket (`agentops audit-track --emit-ticket`) with explicit corrective criteria and a 7-day re-audit gate.

## 6. Autonomous Prep vs. Approval Gates

- **Do autonomously up to 99%**: research, live audits, drafting content/specs/PRs/tests, building local prototypes, opening internal `REQ-*` tickets, preparing 1-line decision briefs.
- **Stop for owner approval only at irreversible boundaries**: spending money/raising ad budgets, public external posting/emailing/outreach, production deploys/DB writes, destructive deletes, or legal/login/2FA gates.
- Never end a review or cycle with a lazy "nothing needed": always surface the **top newly discovered opportunity, bottleneck, or kill recommendation** backed by live data.
