# 04 - UI / UE, Visual Consistency & Multi-Viewport Acceptance

Applies to all websites, consoles, mobile pages, interactive components, and HTML prototypes.

## 1. Preserve Existing Design Systems

1. **Inspect before editing**: Check live code, uncommitted changes, and sibling pages first; capture before-screenshots on existing screens and never overwrite another track's UI fixes with stale templates.
2. **Reuse the site shell**: New pages share existing headers, nav, footers, containers, tokens, type scale, spacing, light/dark themes, and breakpoints. Never create standalone shadow layouts for SEO, ads, or extra languages.
3. **Visual restraint**: Avoid nested border soup, badge clutter, and uppercase eyebrow spam. Match project `DESIGN.md` weights/hierarchies and declare explicit CSS transitions (never `transition: all`).
4. **Consumer-grade polish**: Build end-user experiences (landing, chat, wallet, onboarding) like refined consumer apps, never utilitarian admin tables.

## 2. Micro-Interactions & Zero Shift (`CLS <= 0.01`)

1. **Smooth sliding indicators**: Use `transform` + `width/height` transitions for tabs, segmented controls, filters, and active nav indicators.
2. **Zero-width-shift copy buttons**: Swap only the icon to a green checkmark for ~`1.5s`; never change button text or nudge neighbors (`0px` shift).
3. **Pre-hydrated async chrome**: Async banners, announcements, or auth controls that shift above-the-fold flow should render Frame 0 from a tiny expiring local snapshot (reconciling silently after fetch). Animate expand/collapse cleanly (`150-220ms`) and honor `prefers-reduced-motion`.
4. **Ultrawide & narrow edge alignment**: Align full-width banners edge-to-edge with the navbar (avoid cramped centered bars leaving close buttons stranded on `2560px` monitors). Use `tabular-nums` for countdowns/prices/balances, keep close buttons grouped beside actions, and expose `--promo-banner-height` so full-viewport workspaces subtract it accurately.
5. **High-contrast readable palettes**: Reserve intense accent hues (e.g., gold) for badges, key digits, borders, and countdown pills; keep body copy crisp in both light and dark themes.

## 3. Honest Data & Complete States

1. **Real data only**: Never fabricate toy code demos, fake receipts, fake waveforms, or inflated cross-tier discounts. Show exact precision and transparent cap rules.
2. **Complete state coverage**: Cover loading, empty, error, syncing, cancel/retry, quota-exhausted, and success states. Add search/grouping/pagination for long lists and keep mobile inputs `>=16px` to prevent unwanted zoom.
3. **Seamless unauthenticated flows**: Gate protected actions via auth modals that preserve target URL and drafts across tab switches and OAuth returns.
4. **Pure prototype canvases**: Keep simulated product screens completely free of internal route tags, test notes, or checklists; place demo toggles in an outer toolbar.

## 4. Mandatory Real-Browser Visual QA

1. **Matrix**: Affected pages and key locales x **`2560px` (when full-width chrome exists) / `1440px` / `768px` / `375px`** x **light & dark themes**.
2. **Inspect**: Header-to-footer rendering, zero horizontal overflow (including inside drawers/modals via `minmax(0, ...)` and `min-width: 0`), clean translation wrapping, no double scrollbars, zero Console/CSP/Worker errors, measured `CLS`.
3. **Record & re-verify**: Document reference page, viewports, themes, metrics, and screenshot paths. Fix unapproved differences before release and re-verify live production after deploy.
