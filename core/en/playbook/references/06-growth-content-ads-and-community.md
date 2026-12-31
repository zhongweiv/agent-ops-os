# 06 - Growth, Content, SEO/GEO, Paid Ads & Community Operations

Universal rules for acquisition, technical writing, search & AI-engine visibility (GEO), paid ads, channel distribution, and customer operations.

## 1. Outcome-Driven KPI Discipline

1. **Outcomes beat output volume**: Never treat post count or submission count as done. Track live approved listings, indexing, AI citation share (GEO), ad ROI, and real funnel UV -> signup -> activation -> first payment -> retention.
2. **Know the audience before drafting**: Tailor topics to each platform's real reader intent, discussions, and historical performance. Never spray generic promo copy.
3. **Risk circuit breaker**: On deletion, throttling, suspension, or policy alerts, stop posting to that channel immediately, diagnose the root cause, and wait for explicit clearance before resuming.

## 2. Content Quality, De-AI Polish & Uniqueness

See [seo-geo-content-standards.md](../../modules/seo-geo-content-standards.md), [mobile-content-formatting.md](../../modules/mobile-content-formatting.md), and [visual-generation-craft.md](../../modules/visual-generation-craft.md):

1. **Standalone usefulness test**: Removing every product link must still leave a genuinely helpful, reproducible post backed by real logs, benchmarks, or debugging insights.
2. **Strip AI tells**: Remove formulaic openers, fake contrasts, dash spam, cookie-cutter numbered templates, cramped wide tables, and hollow conclusions.
3. **One channel, one original piece**: Never repost or lightly spin the same article across sites (even when `canonical_url` exists). Throttle high-scrutiny communities (e.g., <=1 post/week) and limit self-links to 0-2.
4. **Draft first, approve before publishing**: Stage clean drafts and visuals first (`Save draft` only); never click `Publish` without explicit approval.
5. **High-craft visuals**: Avoid sloppy code-drawn diagrams for editorial artwork; match exact target ratios and inspect both full-res and `339px` mobile width.

## 3. Separating Evergreen SEO/GEO from Short Promos

1. **Never pollute evergreen surfaces**: Keep short holiday promos, temporary bonuses, and limited trial boosts out of SSR titles/metas, `llms.txt`, `llms-full.txt`, pricing Markdown, directories, and OSS PRs.
2. **Honest annual refresh**: Update year labels in evergreen comparison titles while preserving real historical audit/verification dates.
3. **Canonical URLs vs short UTMs**: Append lowercase short UTMs (`?utm_source=<src>&utm_medium=<med>&utm_campaign=<slug>`, `a-z0-9_-`, max 32 chars each) on promotional distribution links. Keep directory listings, OSS PRs, Sitemaps, and IndexNow URLs **completely clean without UTMs**.
4. **Multi-engine pushes & baselines**: Push IndexNow and refresh Sitemaps after evergreen updates; track periodic GEO citation baselines.

## 4. Paid Ads Discipline

1. **Protect learning phases**: Never rewrite stable RSA copy, keywords, bids, or budgets for a short 3-day holiday campaign.
2. **Match native promo semantics**: Check actual extension enums before attaching promotions — never mislabel top-up bonuses as flat discount coupons. Confirm ambiguous copy before launching.
3. **Policy & rejection preflight**: Inspect recent rejections and appeals before adding assets. During sensitive review windows, pause risky wording and sanitize triggers first.
4. **Stop-loss & daily course-correction**: Define daily cap, total cap, and test window upfront. Never run multi-day plans blindly to the end — inspect core metrics daily and adjust or pause the moment stop-loss triggers fire.

## 5. Notices, FAQs & Email Deliverability

1. **Notice taxonomy & freshness**: Sync user-visible changes via accurate notice categories (`release` new launches only / `promo` limited events / `pricing` pure price changes / `event` platform upgrades / `maintenance` ops). Never pin stale early-version posts, hardcode live prices, or leak internal costs/providers.
2. **FAQ-first cost control**: Capture recurring questions in structured dynamic-slot FAQs so deterministic matches resolve at zero LLM cost.
3. **Bounce-rate safeguard**: When bounce rates approach warning thresholds (e.g., `5%`), ban cold bulk promo blasts to legacy lists; use in-app banners, notification bells, changelogs, and community channels instead.
