# Project DESIGN.md (Layer D Visual Starter Template)

Copy to `<your-repo>/DESIGN.md` to lock brand identity and prevent unrequested UI drift.

## 1. Brand & Navigation
- Brand mark & wordmark sizing: `<spec>`
- Header height & background opacity: `<spec>`
- Theme switcher placement: `<e.g. footer and mobile drawer>`

## 2. Color Tokens (Light & Dark)
- Primary background: `<light / dark>`
- Surface / elevated card: `<light / dark>`
- Primary text & muted text: `<light / dark>`
- Primary accent & destructive states: `<light / dark>`

## 3. Typography & Layout
- Body font & monospace font stack: `<spec>`
- Button / tab font weight: `<e.g. 500>`
- Container max-width & responsive breakpoints: `2560px / 1440px / 768px / 375px`

## 4. Interaction & Motion Rules
- Tab / filter active indicators: smooth `transform` sliding highlight
- Copy buttons: icon-only green check swap (`0px` width shift)
- Async banners / chrome: Frame-0 pre-hydration (`CLS <= 0.01`)
- Explicit CSS transitions only (never `transition: all`)
