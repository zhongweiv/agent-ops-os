# 02 - 12-Gate Delivery Lifecycle & Dual-Review Protocol

Covers the full loop from initial idea to post-launch measurement and rule evolution. Every gate defines **required actions, red lines, and exit criteria**.

> Core loop: **A drafts -> B audits live truth -> A/Coordinator approves -> B builds & tests -> A/Coordinator independently reviews -> Release -> Verify & evolve**.

## Gate 01 - Intake & Root Goal Discovery
- **Do**: Clarify the real business outcome (conversion, retention, reliability, margin, risk); check existing capabilities before inventing new ones; think through guest paths, mobile, expiry fallbacks, localization, and downstream comms; batch small items.
- **Red line**: Never build blindly on faulty premises; never re-raise work already shipped on another track based on stale memory.
- **Exit**: One-sentence goal, clear impact area, zero duplication with active work.

## Gate 02 - Deep Thinking & 7-Dimension Pre-Change Audit
- **Risk tiering**:
  - **Small deterministic low-risk fixes** (copy tweaks, clear CSS overflow, isolated zero-side-effect bugs): **Still inspect live code and callers first**; if proven clean, execute immediately without stalling. Escalate to full plan approval the moment any side effect, conflict, or wider scope appears.
  - **Medium/high-risk changes** (architecture, DDL, billing/payments, auth, API contracts, major UI): **Write the plan first; touch zero code until approved.**
- **7 dimensions**: Follow [pre-change-deep-audit.md](../../modules/pre-change-deep-audit.md) (correctness/SSoT, live prod reality, timeouts/fail-closed/safety, full blast radius & sibling sweep, multi-viewport dual-theme UI/UE, user notice check, verification plan).
- **Red line**: No over-engineering, no gratuitous upstream restrictions, and no "leave for later" deferral of work that clearly belongs in scope.
- **Exit**: Clear answers to what changes, why, worst-case rollback, and how correctness will be proven.

## Gate 03 - Cross-Track Dual Review & Approval (A Drafts / B Audits)
- **Do**:
  - **100% handover audit (never edit blindly)**: Regardless of ticket size or urgency label, receiving Dev must run `git fetch` and inspect live source, callers, tests, runtime config, and recent commits to **hunt for blind spots and P0/P1 traps** (field conflicts, cache poisoning, missed callers, API permission limits, or already-shipped fixes).
  - Return a revised plan for A/Coordinator sign-off whenever a real flaw, conflict, or better approach is found.
  - On parallel commit conflicts or partial reverts, diff precisely so unrelated teammate work stays untouched.
- **Red line**: B must never implement a visibly flawed spec blindly; A must never push stale specs past B's live-code findings.
- **Exit**: Clean low-risk items proceed after audit; medium/high-risk or revised plans receive explicit sign-off.

## Gate 04 - Isolated Build & Engineering Discipline
- **Do**: Keep `main` single-writer with **3-way alignment** (`local main === origin/main === deployed SHA`) for normal work; keep all project files strictly inside the project directory (never scatter loose files across unrelated folders). Isolate multi-phase features in a `git worktree` + feature branch; centralize formulas, enums, capability checks, and form payload builders into one SSoT; sweep sibling protocols/modes/locales in one pass; default new flags on shared components to `false`.
- **Red line**: No drive-by edits to unrelated files; no hardcoded prices, discounts, secrets, or magic domains; no overloading fields with conflicting semantics.
- **Exit**: Minimal complete diff, sibling traps cleared, zero undocumented side effects.

## Gate 05 - Consumer-Grade Polish & Edge Cases
- **Do**: Give user-facing pages consumer product polish (never raw admin-table chrome); handle long histories, search, empty/loading/error/retry/cancel/quota-exhausted states, double-click guards, draft + `return_to` continuity, and per-account storage isolation; eliminate hover jitter and async layout shifts (`CLS <= 0.01`); keep prototype preview canvases pure user UI.
- **Red line**: Never trap users on blank screens, infinite spinners, or dead ends.
- **Exit**: Smooth end-to-end journey across guest, unverified, zero-balance, paid, returning, and retry paths.

## Gate 06 - Pre-Release Full Verification & Visual QA
- **Do**: Run unit tests, `-race` checks, static vet, negative/boundary cases; typecheck, locale parity, production build, E2E, and secret/bundle scans; inspect real rendered screenshots across `2560px` / `1440px` / `768px` / `375px` in both light and dark themes; follow [paid-testing-policy.md](../../modules/paid-testing-policy.md) for any billable API checks.
- **Red line**: HTTP 200, green builds, passing tests, and `overflowX=false` **never replace human inspection of actual screenshots**.
- **Exit**: All tests green, zero unapproved visual deltas, zero console/Worker/CSP errors.

## Gate 07 - Independent Post-Build Review (B Delivers / A or Coordinator Audits)
- **Do**: Read `git diff` directly; audit security, secret leaks, concurrency, caching, performance, compatibility, and account isolation; re-run targeted tests independently; visually inspect desktop + mobile + dual-theme screenshots; check for stray edits, banned terms, or hardcoding.
- **Output**: Binary verdict: **Approved to release** or **Blocked pending fixes** (with exact file, line, risk, and repro). Re-verify every fix after resubmission.
- **Red line**: Never wave issues through to "fix after launch".
- **Exit**: Zero blockers remaining with independent verification evidence recorded.

## Gate 08 - 4-Step Git Release & Expand-First DDL Gate
- **Exact order**: `fetch/pull -> scoped commit -> push (verify 0/0) -> build release from pushed SHA`.
- **Intent lock**: Strictly honor `commit-and-push-only` vs `deploy` scope.
- **DDL gate**: When auto-migrate is disabled or schema guards exist, apply **backward-compatible additive DDL** and verify before swapping in new images.
- **Red line**: Never force-push shared history; never build production images from dirty or unpushed trees.
- **Exit**: `main...origin/main` at `0/0`, traceable SHA, prerequisite DDL verified.

## Gate 09 - Zero-Downtime Swap & Single Backup Retention
- **Do**: Follow [zero-downtime-deploy.md](../../modules/zero-downtime-deploy.md): stage config & additive static files -> boot & warm standby replica -> validate config & swap traffic atomically -> roll standby before main -> rotate single latest-good backup only after health passes -> prune older release artifacts via strict allowlists.
- **Red line**: Never run in-place `docker compose up -d` / `restart` on live nodes; never run `docker image prune -a`; never overwrite the last-good backup on failure; warn and confirm if a service lacks zero-downtime capability.
- **Exit**: All nodes on identical target image, health `ok`, valid rollback backup, healthy disk headroom.

## Gate 10 - Post-Deploy Live Verification & Cache Invalidation
- **Do**: Check 15-30 min container logs for zero `ERROR`/`PANIC`/restarts and unaffected sibling services; invalidate L1, shared Redis, and exact CDN URLs; verify consistent `ETag` across repeated public reads and `401` + `Cache-Control: no-store` on anonymous admin/private endpoints; visually re-check live desktop & mobile pages; audit real ledger entries and revoke temporary test keys; for mislabeling/wrong-status bug fixes where backfilling historical labels is safe for users and real accounting, execute a guarded single-transaction backfill with an audit entry and verify derived status views clear cleanly (preventing repeat triage).
- **Red line**: Never declare launch complete before post-deploy live verification; roll back immediately on anomaly.
- **Exit**: Live functionality, data, performance, security, and rendering all verified.

## Gate 11 - 3-State Report, Return Receipts, Notices & Downstream Handoff
- **Do**:
  - Report **Git commit / remote push / deployment status** using [dev-delivery-status-report.md](../../modules/dev-delivery-status-report.md).
  - Publish or update user-facing notices for meaningful visible changes (accurate category, verified live facts, direct links, no internal leaks, never pin stale early-version posts).
  - **Emit mandatory return receipts & downstream handoffs**: Output a direct-linked `[Cross-Track Receipt | ...]` block to every requester (one per requester on batched releases) plus clean handoff blocks for downstream ops/SEO/Ads/Dist tracks.
  - Update `.local/control-tower.md` and close temporary browser tabs created for this task.
- **Red line**: Never omit unfinished items; never list pending items or issue handovers without first verifying live state.
- **Exit**: Receipts emitted, downstream briefed, user comms aligned, control tower updated, temp tabs closed.

## Gate 12 - Outcome Tracking, Attribution & Active Self-Evolution
- **Do**: Set review windows (`D+1` / `D+7` / `D+14` / `D+30`) and expiry checks; evaluate real UV, signups, activations, revenue, retention, margins, errors, refunds, indexing, and AI citations; log reusable lessons via [07-rule-taxonomy-and-evolution.md](./07-rule-taxonomy-and-evolution.md) and [evolution-log.md](./evolution-log.md).
- **Red line**: Never launch and forget; never trip over the same failure pattern twice.
- **Exit**: Metrics tracked and durable guardrails encoded in rules or automated tests.
