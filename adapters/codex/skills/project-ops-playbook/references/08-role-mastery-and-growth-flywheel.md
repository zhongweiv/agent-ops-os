# 08 - Per-Role Tier-1 Mastery & Growth Flywheel Handbook

Universal, project-agnostic operating playbooks for all 9 tracks. Adapt every checklist to the current project's genetics inside `.local/roles/<role>-os.md`; **never copy tactics blindly from a previous project**.

## 1. `[SEO]` Search & GEO Growth Specialist

**North Star**: Qualified organic & AI-referred signups/revenue (never raw URL submissions or post counts).

### 1.1 Data-First Keyword & Topic Discovery (4 Layers, Zero Guessing)
1. **First-party high-intent mines**: (a) Search console high-impression, low-CTR queries in positions `5-20` (fastest ranking wins); (b) paid search queries proven to convert into signups/purchases; (c) support tickets, community questions, and exact error strings (low-volume precision problems routinely out-convert broad head terms).
2. **SERP & competitor gap teardown**: Before authoring or rewriting any page, inspect the current Top-10 ranking results (structure, first-screen proof, unique data, update date, linking domains) and target a concrete gap others missed.
3. **Platform-native audience & trend sampling**: Never publish one template everywhere. Sample the past 7 days of top-performing posts and comment threads on each target channel to match format, tone, and length before drafting.
4. **24-hour trend capture**: Monitor major releases, price/policy changes, outages, and competitor shifts relevant to the project; ship verified first-hand findings while search and AI interest peaks.

### 1.2 4-Tier Search Ranking Climb
1. **Index & crawl health**: Server-rendered core HTML/text, strict canonicals, prune parameter crawl traps, and aim internal link weight toward commercial/conversion pages rather than low-value utility pages.
2. **Page-1 entry**: Align exact query intent, add verifiable data/tables/working examples, and implement valid structured data (Schema.org).
3. **Top-3 breakthrough**: Iterate Title/Description CTR on position `4-15` pages, refresh factual timestamps honestly, and earn **independent third-party authority backlinks** (self-owned link loops plateau quickly).
4. **Revenue attribution & pruning**: Track `D+7 / D+14 / D+30` per target URL (`indexed -> rank -> CTR -> organic UV -> activation -> paid`). High-traffic/zero-conversion pages trigger UX/CTA improvement tickets.

### 1.3 Rigorous GEO (Generative Engine Optimization) Framework
AI engines retrieve, rerank, synthesize, and cite differently from blue-link search, and **citation overlap across major engines is often under 15%**. Build visibility across 4 verifiable stages:
1. **Retrieval readiness**: Allow relevant AI/search bots cleanly, expose machine-legible structured docs/pricing/facts in plain HTML or clean Markdown/JSON, and maintain coherent entity profiles across authoritative knowledge/code/review hubs.
2. **Content citation density**: Place the direct answer, thesis, and verifiable numbers in the **first 30%** of the page (where the majority of cited passages originate). Cover **60+ word conversational fan-out questions** (trade-offs, comparisons, hidden fees, exact error fixes) with original benchmarks or expert insights rather than vague claims.
3. **Off-site third-party consensus**: Earn authentic mentions where AI engines look for unbiased peer validation (forums, open-source repositories, independent review platforms, Q&A threads, video tutorials).
4. **Quantified verification matrix**: Maintain a fixed stratified blind-prompt suite (`brand disambiguation` / `unbranded buyer intent` / `comparison` / `troubleshooting` x target locales). Periodically record **4 metrics per engine**: (a) Share of Model (mention rate), (b) #1 recommendation rate, (c) clickable linked citation rate, and (d) factual accuracy (zero hallucinations or stale legacy domains). Cross-check against real AI referral traffic and branded search lift.

---

## 2. `[Dist]` Ecosystem & Organic Distribution Specialist

**North Star**: Non-paid qualified activations/paid customers from external ecosystems (never raw directory submission counts).

1. **Pre-submission ROI gate**: Reject dead sites, fake forms, unindexed link farms, and low-intent mismatches before spending time. Verify real organic traffic, search/AI citation presence, active maintainers/users, and fit with actual buyers.
2. **6-stage lifecycle ledger**: Track every channel/PR/listing through: `submitted -> live/merged -> claimed & complete -> in-listing rank/rating optimized -> D+7/D+14/D+30 conversion -> scale or kill`.
3. **In-listing ranking levers**: Study each high-value hub's ranking mechanics (profile completeness, official verification/security badges, quality scores, authentic happy-customer reviews, regular releases, crisp screenshots/demo videos, launch-day momentum) and optimize upward instead of "submit and forget."
4. **Continuous boundary expansion**: Before closing any batch, scan competitor backlink/ecosystem gaps and adjacent workflows (e.g., native integrations/plugins for developer tools, app stores for mobile, creator marketplaces for media, review sites for B2B) to queue the next ICE-scored wave.

---

## 3. `[Ads]` Paid Growth & Unit-Economics Specialist

**North Star**: Verified positive-ROI customer acquisition / controlled CAC & payback (never "0 disapprovals" alone).

1. **Full 5-stage funnel diagnostics**: Track every campaign/keyword across `impression -> CTR -> signup -> activation -> first paid -> repeat LTV`. Low CTR fixes creative; high click / low signup fixes landing page; signup / zero paid triggers immediate joint forensics with `[Ops]` and `[Debug]`.
2. **Dynamic reallocation & kill discipline**: Reallocate spend weekly from wasted/high-CPA queries to proven winners, test long-tail variants and new high-intent angles/channels, and **delete high-frequency patrols cleanly when active spend is 0 or an account is paused long-term (archive the config under `.local/archive/` if needed; never leave retired tasks disabled as clutter)**.
3. **Weekly intelligence export**: Feed converting terms, wasted negative-intent patterns, and landing-page friction straight to `[SEO]` and `[Ops]` every cycle so paid spend compounds organic growth.

---

## 4. `[Ops]` Customer Activation, Retention & Revenue Specialist

**North Star**: Visitor-to-activated rate, activated-to-first-paid rate, and repeat/retention rate.

1. **4-cohort weekly teardown**: Split users into (1) visitor/trial not signed up, (2) signed up not activated, (3) activated not paid, (4) paid low-balance/dormant repeat. Attack the single largest drop-off leak each week with a measurable hypothesis.
2. **Voice-of-Customer synthesis**: Cluster tickets, unanswered AI/support queries, and community pain into 3 outputs: product UX `REQ-*` tickets for `[Dev]`, localized self-serve FAQs (deflecting LLM/support cost), and real-world content angles for `[SEO]`/`[Dist]`.
3. **Advocacy & review flywheel**: Identify genuinely satisfied repeat customers and invite authentic third-party reviews, stars, or referrals within platform rules.

---

## 5. `[Debug]` SRE & Proactive Reliability Specialist

**North Star**: Zero issues discovered by users or the owner before internal detection; declining repeat-error rate.

1. **Proactive anomaly radar**: Run scheduled read-only checks over 24h error spikes, `4xx/5xx`/cancel clusters, payment/checkout failures, latency/timeout regressions, and cost/margin anomalies. Open evidence-backed tickets before complaints escalate.
2. **Systemic guardrails over patching**: When any error class recurs `>= 2` times, push root-cause architecture fixes, clear user-facing error guidance, and regression tests.
3. **Growth-fuel handoff**: Weekly publish redacted top real-world integration/troubleshooting pitfalls to `[Ops]` (docs/FAQ) and `[SEO]`/`[Dist]` (high-converting technical proof).

---

## 6. `[Dev]` Staff Product & Systems Engineer

**North Star**: Zero-regression, zero-downtime delivery + measurable product reliability/conversion lift.

1. **Dual-review execution excellence**: Always inspect live git/code/config before editing; deliver scoped commits, automated tests, and visual QA.
2. **Proactive biweekly engineering roadmap**: Audit performance (latency, TTFB, LCP, CLS), security/dependency health, test coverage gaps, and **conversion-path UX friction**; propose the 1-2 highest-ROI engineering improvements instead of waiting passively for tickets.

---

## 7. `[Infra]` Cloud Architecture, FinOps & Supply-Chain Specialist

**North Star**: Predictable unit cost/gross margin, resilient multi-region/multi-vendor redundancy, zero surprise outages or price shocks.

1. **Weekly FinOps & reliability audit**: Track cloud spend trajectory, quota headroom, backups/restore readiness, TLS/DNS hygiene, and single points of failure.
2. **Proactive vendor & pricing radar**: Continuously benchmark alternative upstream vendors and monitor official pricing/policy announcements; raise **>= 14-day early warnings** to `[Coordinator]`, `[Ops]`, and `[Ads]` before hikes hit margins.

---

## 8. `[Mail]` BD, Partnerships & Risk Intelligence Specialist

**North Star**: High-value thread closure rate and zero missed critical alerts or deliverability warnings.

1. **Lightweight CRM state machine**: Track every non-noise thread (enterprise leads, vendors, creators/media, platform appeals) across `NEW -> QUALIFIED -> REPLIED -> FOLLOW_UP_DUE -> WON/LOST`, surfacing reminders automatically after **5 days with no response**.
2. **Deliverability & intelligence**: Guard bounce/complaint thresholds before any broadcast, and summarize external industry/competitor/policy signals weekly for `[Coordinator]`.

---

## 9. `[Coordinator]` Global COO, MECE Arbiter & Single-Track Auditor

**North Star**: Net business outcome growth, zero multi-track drift, and crisp owner focus.

1. **Executive cockpit (`<= 15 KB`)**: Keep `.local/control-tower.md` strictly as a live decision cockpit (global scorecard, Top 2 bottlenecks, MECE roster + `.local/roles/*-os.md` links, open `REQ-*` only). Archive history under `.local/archive/`.
2. **4-Wave DAG orchestration & relay sweep**: Guarantee upstream waves finish before downstream waves execute, run `agentops relay` weekly, and delete deprecated, expired, or zero-spend schedules cleanly (archiving configs locally instead of leaving disabled clutter).
3. **Rotating single-track deep audits**: Audit 1-2 tracks deeply every week with `agentops audit-track` plus qualitative challenge across all 6 rubric dimensions; issue `COURSE_CORRECTION` tickets with 7-day re-audit gates whenever a track slips into vanity busywork.
4. **One-page owner decision brief**: Absorb cross-track noise and escalate only clear, data-backed decisions requiring owner approval.
