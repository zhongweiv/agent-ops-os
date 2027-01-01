---
name: pre-change-deep-audit
description: Apply before modifying any code, config, script, database DDL, deployment workflow, or UI; covers seven-dimension pre-change audit, zero regression, SSoT, bounded timeouts, UI/UE, announcements, and verification closure.
---

# Seven-Dimension Pre-Change Deep Audit

Before editing any code, config, script, database schema, deployment workflow, or UI, complete this seven-dimension audit:

## 1. Correctness, Zero Regression & Root-Cause Design
- Read upstream/downstream code, contracts, existing tests, DB/cache constraints, idempotency, and transaction boundaries.
- Verify real parameter enums and behavior on external APIs, SDKs, and runtime versions before coding.
- Reject duct-tape workarounds: never overload unrelated columns with conflicting semantics or scatter magic strings; drive behavior from domain capabilities and a single source of truth (SSoT).

## 2. Live Production Safety (Reality First)
- Run `git fetch` and inspect live running images, config keys, schema, and runtime data before coding or deploying; never trust stale drafts or chat memory.
- When auto-migrate is disabled or schema guards are active, always execute **backward-compatible additive DDL -> verify -> zero-downtime swap**.
- Enumerate failure/abuse counter-cases upfront on payments, auth, billing, routing, balances, object storage, and webhook verification.

## 3. Performance, Resilience & Misuse Protection
- Apply **bounded timeouts**, **backpressure**, and **bulkhead isolation** end to end.
- Never swallow errors or overwrite good state with partial fetches: never advance sync cursors, zero historical rows, or write partial responses into shared caches on error or truncation.
- Validate/normalize config inputs, block secrets from plaintext columns, and share one payload builder across all edit and quick-toggle forms.

## 4. Full Blast Radius & Sibling Sweep
- Search every caller, shared component, type, import/export tool, locale file, template, deploy script, and sibling branch so the entire class of bug is closed in one pass.
- **Controlled historical backfill for mislabeled records**: After fixing a mislabeling, misclassification, or wrong-status bug, if correcting existing stored labels has zero impact on user rights, real accounting, or objective facts, run a guarded single-transaction backfill (exact predicates + row-count assertion + audit log + refresh derived summaries/status views) so future developers and audits do not re-open old noise as an unfixed bug. Never rewrite real amounts, balance movements, or genuine failures.
- Never hardcode live prices or discounts in landing pages, comparisons, locales, or FAQs; invalidate L1, shared cache, and exact CDN URLs after pricing/catalog changes and verify live parity.

## 5. Multi-Viewport, Cross-Platform & Full-State UI/UE
- Apply the matching product-type bar: Web (`2560/1440/768/375px`, light/dark, `CLS <= 0.01`), Mobile App (safe areas, offline/cold-start, `>=16px` inputs), Desktop (resize/HiDPI, permissions, upgrade safety), Game (frame pacing, save compat, aspect safe zones), Backend/CLI (exit codes, `--dry-run`, SemVer, client fan-out).
- Sweep all sibling states (logged-out, logged-in, modals, drawers, hover jitter, loading/empty/error/retry/return); generate & QA media assets locally before uploading.

## 6. User Notices for Meaningful Changes
- Publish or update user-facing notices for visible launches, deprecations, pricing changes, major features, policy changes, or key fixes using accurate categories, live facts, no hardcoded prices, and zero internal leaks. Skip noise notices for pure internal refactors.

## 7. Verification Path & Continuous Learning
- Define concrete verification upfront (unit, `-race`, typecheck, build, live data reconciliation, visual screenshot review).
- Promote novel recurring failure patterns back into durable rules or the evolution log.
