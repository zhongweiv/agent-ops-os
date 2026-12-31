---
name: seo-geo-content-standards
description: Apply when writing, editing, auditing, illustrating, or distributing SEO/GEO content, technical blog posts, community answers, social threads, or directory submissions.
---

# SEO / GEO & External Content Standards

## 1. Real Evidence, Zero Template Fluff
- Never draft without firsthand benchmarks, error logs, packet captures, or a real engineering problem.
- Remove every self-link mentally: the article must still offer standalone value to engineers.
- Cut generic openers, formulaic three-part outlines, hollow closers, and sales pitch tone. Run real readability editing, not regex checks alone.

## 2. Cross-Platform Uniqueness & Circuit Breakers
- **Never cross-post or spin the same article across channels** (even when `canonical_url` exists). Give each platform a distinct topic angle, structure, and cover image.
- Keep self-links to `0-2` per long-form article; cap high-scrutiny communities (e.g., `<=1` post/week).
- Halt posting to any channel immediately upon deletion, throttling, suspension, or warning alerts until explicitly cleared.

## 3. Draft-Only Safety & Tab Hygiene
- Prepare title, tags, formatted body, and cover inside the editor and click **Save draft only**; never click `Publish` without explicit approval.
- Never bypass anti-automation challenges; hand off staged drafts for manual publishing in a regular browser.
- Close each temporary channel tab right after verification (see [browser-tab-cleanup.md](../browser-tab-cleanup/SKILL.md)).

## 4. Visual Dimensions & Dual-Scale Review
- Blog covers: `1000x420` or `1600x840` / `16:9`; wide newsletter headers: `2.35:1`; vertical carousels: `3:4` full-bleed.
- Pair with [visual-generation-craft.md](../visual-generation-craft/SKILL.md) and [mobile-content-formatting.md](../mobile-content-formatting/SKILL.md), inspecting every final asset before upload.

## 5. SEO + GEO Dual Structure
- Use unique canonical URLs, one clear H1 with semantic H2/H3s, custom meta descriptions, and structured Schema.
- Write self-contained factual statements with conditions, versions, dates, and measured before/after numbers plus honest caveats.
- Keep short promos out of SSR, `llms*.txt`, directories, and OSS PRs. Use lowercase short UTMs on promotional links; keep directories, PRs, Sitemaps, and IndexNow URLs clean without UTMs.
