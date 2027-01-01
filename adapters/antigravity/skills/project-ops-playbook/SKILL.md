---
name: project-ops-playbook
description: >-
  Universal multi-track collaboration, 12-gate engineering and dual-review
  lifecycle, architecture anti-regression, UI/UX visual acceptance,
  zero-downtime operations, outcome-driven growth/SEO/Ads/community ops, and
  self-evolving rule governance playbook across all projects.
---

# Project Ops Playbook - Multi-Track Collaboration, 12-Gate Delivery & Evolution

Companion handbook to [core-os.md](../../rules/AGENTS.md), packaging battle-tested operating patterns for multi-track AI coding workflows, dual review, anti-regression engineering, visual QA, zero-downtime deployment, growth operations, and self-evolving rule governance.

## 1. Quick Routing by Scenario

| Scenario | Read First |
| --- | --- |
| Track setup, roles, creating project conversations, handover tickets, `.local/control-tower.md` | [01-multi-track-org-and-control-tower.md](./references/01-multi-track-org-and-control-tower.md) |
| Intake, mandatory handover review, dual-review loop, testing, rollout, retro | [02-lifecycle-gates-and-dual-review.md](./references/02-lifecycle-gates-and-dual-review.md) |
| Backend, gateway, billing, caching, concurrency, pagination, cross-module safety | [03-architecture-and-anti-regression.md](./references/03-architecture-and-anti-regression.md) |
| Frontend pages, micro-interactions, prototypes, themes, responsive visual QA | [04-ui-ux-and-visual-acceptance.md](./references/04-ui-ux-and-visual-acceptance.md) |
| Zero-downtime swaps, single backup, paid-test control, permissions, browser/mail hygiene | [05-deploy-ops-security-and-hygiene.md](./references/05-deploy-ops-security-and-hygiene.md) |
| Growth, SEO/GEO, content publishing, visuals, short UTMs, paid ads, community ops | [06-growth-content-ads-and-community.md](./references/06-growth-content-ads-and-community.md) |
| 4-layer rule taxonomy, anti-duplication, context budget hygiene, 6-step project bootstrap | [07-rule-taxonomy-and-evolution.md](./references/07-rule-taxonomy-and-evolution.md) |
| Tier-1 proactive mastery playbooks for all 9 roles, GEO/SEO rigor, DAG cadence & track audits | [08-role-mastery-and-growth-flywheel.md](./references/08-role-mastery-and-growth-flywheel.md) |
| Anonymized historical lessons and promoted rules | [evolution-log.md](./references/evolution-log.md) |

## 2. Non-Negotiable Backbone

1. **Single write owner**: Only 1 active Dev track writes the main repository and deploys production at a time.
2. **Audit every handover + dual-review loop**: Dev always runs `git fetch` and inspects live source/config first. Medium/high-risk or flawed items follow **A drafts -> B audits -> A/Coordinator approves -> B builds & tests -> A/Coordinator independently reviews diff/screenshots -> Release**.
3. **Live truth over memory**: Verify live state before calling anything pending or broken; verify before and after every release; builds and HTTP 200 never replace human visual inspection.
4. **Mandatory return receipts**: Emit a direct-linked receipt block back to every requester on completion or blocker and sync `.local/control-tower.md`.
5. **Owner mindset & zero procrastination**: Report in 3 concise parts with timestamps; finish in-scope low-risk work immediately instead of deferring it.

## 3. Active Self-Evolution (Per-Closure + Weekly Log Mining)

1. **Signals**: User corrections or mandates, patterns repeating >=2 times across conversations, production incident root causes, platform rejections, tool quirks, or always-on budget pressure.
2. **Deduplicate first**: Check [07-rule-taxonomy-and-evolution.md](./references/07-rule-taxonomy-and-evolution.md) and existing modules before adding anything; never create duplicate near-synonym files.
3. **Promote & refine**: Log generic patterns in [evolution-log.md](./references/evolution-log.md) (keep project-private lessons in local `evolution-local.md`). Promote confirmed or repeated patterns and run budget/link checks every 15 entries.
