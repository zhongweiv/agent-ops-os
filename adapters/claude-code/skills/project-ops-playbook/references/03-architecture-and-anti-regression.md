# 03 - Architecture Anti-Regression, Reliability, Security & Data Integrity

Universal engineering invariants distilled from real production incidents across multi-node web apps, API gateways, billing pipelines, and SaaS platforms.

## 1. Global Architecture & Single Source of Truth (SSoT)

1. **Reason across the full topology**: Map stateless nodes, split main vs log databases, shared cache & distributed locks, object storage side-channels, and upstream failover/reconciliation before editing.
2. **Capability-driven, never hardcoded exceptions**: Branch on modality, protocol, capability flags, and runtime config rather than scattered model IDs, fixed domains, or parallel constant tables.
3. **SSoT with drift guardrails**: Keep pricing, discounts, capability checks, quota caps, and form payload builders in one authoritative function. Share payload builders across every quick-edit and full-edit entry point so fields never get silently wiped. Add automated CI tests for drift-prone invariants.
4. **Never overload conflicting field semantics**: Add a safe backward-compatible column rather than stuffing new meanings into unrelated legacy columns (such as path or remark fields).
5. **Server-first contract fan-out**: Whenever a shared backend API, error code, or state machine changes, emit a 1:1 alignment checklist for every consuming client (web, mobile, desktop, game, SDK) so clients never drift silently.
6. **Delete dead code after approved rewrites**: Once a team approves replacing an old implementation, remove obsolete live code cleanly (Git preserves full history) so future agents never patch the wrong codebase. Keep chats and production data reversible via archiving/backups.

## 2. Shared Cache Safety & Jitter Control

1. **Detach client cancellation context**: Inside any shared cache fill (`singleflight`, L1, Redis), never pass raw `r.Context()`. Always use `context.WithoutCancel` plus a bounded timeout so one disconnected client cannot poison concurrent callers.
2. **Never cache errors or degraded responses**: Never discard core query errors or cache partial responses as `public`. Return `Cache-Control: no-store` and strip `ETag` on errors.
3. **Targeted cross-layer invalidation**: Invalidate L1, shared Redis, and exact CDN URLs after price/config/notice changes. Never wipe immutable hashed static assets.
4. **Protect semaphores and pools**: Wrap third-party read diagnostics in `singleflight.DoChan` with short independent timeouts so caller cancellation frees read slots promptly.

## 3. Bounded Timeouts, Backpressure, Pagination & Self-Healing

1. **Bound everything**: Every outbound HTTP call, DB transaction, backfill loop, and in-memory cache (e.g., max `1024` entries) requires explicit caps and TTLs.
2. **Bulkhead & slice pagination**: Isolate heavy reconciliation/backfills from hot request paths. Slice third-party APIs with row caps by day or batch instead of wide windows that hit pagination cliffs; retry duplicate boundary pages narrowly.
3. **Fail-closed full-page gate**: Advance sync cursors or zero stale rows **only** after every page completes without truncation, errors, or hitting max-page caps.
4. **Never swallow errors silently**: Persist classified, redacted diagnostic codes for DB, settlement, queue, and streaming errors. Distinguish client disconnects from upstream faults and never disguise upstream failures as empty success.

## 4. Billing, Concurrency, Retries & Security Red Lines

1. **Never auto-retry ambiguous billable submits**: When timeout/disconnect leaves upstream acceptance unknown, hold reservation for reconciliation rather than risking double charges.
2. **Heuristic matches never auto-charge**: Ambiguous reconciliation matches go to manual review or conservative release, never automatic wallet deductions.
3. **Zero secret or margin leaks**: Never expose unit costs, margins, internal provider names/domains, API keys/secrets, raw upstream stack traces, system prompts, or internal enums in public APIs, client errors, frontend bundles, logs, or chat. Enforce backend RBAC and field allowlists; block secret prefixes (e.g., `sk-`) from plaintext config columns.
4. **Verify live external API contracts**: Probe restricted keys, API versions, and polymorphic shapes (`null` / ID string / expanded object) before coding parsers.
5. **Cross-DB discipline**: When main and log databases are physically split, never run cross-DB `JOIN`s. Use bounded primary-DB lookups plus per-page `O(1)` in-memory maps.
