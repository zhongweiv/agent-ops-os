---
name: mobile-content-formatting
description: Apply when drafting, formatting, illustrating, or saving mobile-first 375px long-form articles, social image carousels, or rich-text editor drafts.
---

# Mobile-First 375px Article & Card Formatting

1. **Strong title & first-3-seconds hook**: Lead with concrete savings, bugs, or benchmarks so titles fit cleanly in 2 mobile lines; open immediately with problem + TL;DR bullets.
2. **Short breathing paragraphs**: Target `15px`, `line-height: 1.75`, 2-3 lines per paragraph (~55-85 chars CJK / ~30-45 words EN). Bold only key metrics and conclusions; insert a visual anchor or code block every ~400-600 words.
3. **No wide tables or collapsed newlines**: Avoid 4+ column tables overflowing `375px`. In rich-text/ProseMirror editors, insert paragraphs with real `Enter` presses instead of pasting multi-line `\n` blobs that get swallowed.
4. **Left-aligned code blocks with preserved indentation**: Explicitly set `text-align: left; letter-spacing: 0; white-space: pre; overflow-x: auto;`, use explicit `<br/>` and `&nbsp;` indentation where editors strip whitespace, and keep lines `<=44` monospace chars when targeting `375px` screens.
5. **Keep prices intact & kill orphan lines**: Wrap prices/model labels with `white-space: nowrap` or stack them cleanly; tighten wording to remove 1-2 character trailing orphans; place long URLs on their own `word-break: break-all` line.
6. **Custom summary & source link**: Fill custom summary fields before saving drafts (avoid auto-truncated snippets) and verify source-link fields are actually saved.
7. **Paired vertical carousels**: Prepare `3:4` vertical cards locally first, and attach/optimize the companion carousel post only after the primary article is published so the backlink stays intact.
