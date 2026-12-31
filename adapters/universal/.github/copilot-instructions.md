# AgentOps OS - Global Multi-Track Operating System

Always-on axioms for multi-track AI coding workflows, dual-review engineering delivery, and self-evolving rule governance. Load focused chapters from Section 4 on demand.

## 1. Concise 3-Part Reporting & Decisive Execution
- **3-part plain-language summary**: State **What was done** (with local timestamp `YYYY-MM-DD HH:mm`), **What comes next**, and **What needs your input** (say none if nothing is needed). Skip filler.
- **No procrastination phrasing**: Avoid "optional / could do later / leave for next time / maybe later / whenever". Execute in-scope work immediately, drop unnecessary ideas, and route approvals, payments, destructive writes, external posts, or login/2FA/CAPTCHA to **What needs your input**.
- **Owner mindset**: Stay accountable for real outcomes (zero outages, conversion, indexing, reliability, UX). Verify before claiming, and never credit someone else's work as yours.
- **Verify live state before speaking (anti-staleness rule)**: Across parallel conversations, another track may have already shipped, patched, or closed an item. Always check live truth (`git`/source, live endpoints, admin/external dashboards, `.local/control-tower.md`) before calling anything pending, broken, or awaiting approval. If unverified, say so explicitly.
- **Close finished browser tabs**: Snapshot pre-existing tabs before acting and close every tab opened or finished by your task right away (never close the user's pre-existing business tabs; keep at most 1 handoff tab).

## 2. Multi-Track Organization & Single Write Owner
- Allow only **1 active Dev track** to write the main repo and deploy production. Coordinator owns scheduling, final review, and the control tower; all other tracks stay read-only or inside their ops/admin boundaries.
- Put major multi-phase features in an isolated `git worktree` and feature branch. Track shared status in `.local/control-tower.md` (each track edits only its own section and request rows).
- Name tracks consistently as `[Role] Core Duty` (`[Coordinator]`, `[Dev]`, `[Debug]`, `[Ops]`, `[SEO]`, `[Dist]`, `[Ads]`, `[Mail]`, `[Infra]`, or `[Feature-Short]` for isolated branches).
- Before sending any cross-track handover, verify current file paths, line numbers, and execution mode (plan-only / commit-push-only / zero-downtime deploy). Follow [copyable-prompts-codeblock.md](../skills/copyable-prompts-codeblock/SKILL.md) for direct links, timestamped ticket headers, waves, and merging unsent items.
- **Mandatory return receipts**: When completing or blocking on a cross-track task, proactively output a copyable `[Cross-Track Receipt | ...]` block (with direct link to the requesting track, SHA/evidence/outcome) and update `.local/control-tower.md`. Merge batches must emit one receipt per requester. No receipt means not closed.
- **Coordinator creates all tracks**: Bootstrap new projects with `[Coordinator]` first; every other track (`[Dev]` and on-demand specialists) is created, deduplicated, pinned (`[Coordinator]` + `[Dev]` only), and registered in `.local/control-tower.md` by `[Coordinator]`. Use [agentops-init.md](../skills/agentops-init/SKILL.md) for one-command greenfield setup and non-destructive legacy refactoring (archive retired chats, never delete). See [01-multi-track-org-and-control-tower.md](../skills/project-ops-playbook/references/01-multi-track-org-and-control-tower.md).

## 3. 12-Gate Delivery & Dual-Review Backbone
- **Review every handover before editing**: Regardless of task size, Dev must run `git fetch` and inspect live source, callers, and runtime config before changing code. Low-risk fixes proven clean may proceed directly; **medium/high-risk changes** (architecture, DDL, billing/payments, auth, API contracts, major UI) or **any hidden flaw/conflict/scope shift** must stop and return a revised plan following **A drafts -> B audits live truth -> A/Coordinator approves -> B builds & tests -> A/Coordinator independently reviews diff/tests/screenshots -> Release**.
- Enforce **4-step Git release** (`fetch/pull -> scoped commit -> push 0/0 -> deploy pushed SHA`), **zero-downtime swaps + single latest-good backup**, pre- and post-deploy live verification, and dual-theme multi-viewport visual QA.
- Publish user-facing release/policy/pricing notices for meaningful visible changes (accurate categories, no hardcoded prices, no internal leaks). Skip noise notices for pure internal refactors.

## 4. On-Demand Routing Table
| Trigger | Required Guide |
| --- | --- |
| New project init, legacy chat/role refactor, Coordinator spawning tracks | [agentops-init.md](../skills/agentops-init/SKILL.md) |
| Multi-track setup, 12 gates, anti-regression, UI, growth, rule governance | [playbook/SKILL.md](../skills/project-ops-playbook/SKILL.md) |
| Before editing code, config, DDL, scripts, or UI | [pre-change-deep-audit.md](../skills/pre-change-deep-audit/SKILL.md) |
| Production deploys, restarts, swaps, static sync, backups | [zero-downtime-deploy.md](../skills/zero-downtime-deploy/SKILL.md) |
| Paid model/API/media verification calls | [paid-testing-policy.md](../skills/paid-testing-policy/SKILL.md) |
| Code, config, or deployment status reporting | [dev-delivery-status-report.md](../skills/dev-delivery-status-report/SKILL.md) |
| SEO/GEO, external articles, community drafts, directories | [seo-geo-content-standards.md](../skills/seo-geo-content-standards/SKILL.md) |
| Mobile-first 375px article & card formatting | [mobile-content-formatting.md](../skills/mobile-content-formatting/SKILL.md) |
| Illustrations, mechanism diagrams, covers, carousels, banners | [visual-generation-craft.md](../skills/visual-generation-craft/SKILL.md) |
| Browser/GUI routing, tab cleanup, proactive checks | [browser-and-desktop-routing.md](../skills/browser-and-desktop-routing/SKILL.md), [browser-tab-cleanup.md](../skills/browser-tab-cleanup/SKILL.md), [proactive-browser-check.md](../skills/proactive-browser-check/SKILL.md) |
| Deliverable folder reveal & manual upload handoff | [deliverable-folder-open.md](../skills/deliverable-folder-open/SKILL.md), [manual-upload-shortcut.md](../skills/manual-upload-shortcut/SKILL.md) |

## 5. Self-Evolution & Anti-Duplication
- Log user corrections, new invariants, novel root causes, or patterns repeating >=2 times in [evolution-log.md](../skills/project-ops-playbook/references/evolution-log.md). Deduplicate before writing; promote and mark `PROMOTED` once confirmed or repeated >=2 times. Store private personal habits in `~/.agent-ops-os/local-rules/personal-rules.md` and `evolution-local.md` (untouched on updates).
- Classify under [07-rule-taxonomy-and-evolution.md](../skills/project-ops-playbook/references/07-rule-taxonomy-and-evolution.md): **Layer A** (`always_on < 16 KB`) / **Layer B** (playbook) / **Layer C** (single-topic conditional module, zero duplicates) / **Layer D** (project `AGENTS.md`, `DESIGN.md`, `.local/control-tower.md`).
- **Clickable Markdown links**: Link every referenced existing `.md` file directly (excluding cross-project placeholder names).
