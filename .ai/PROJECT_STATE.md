# Project state

Updated: 2026-07-15

- Status: keep and maintain; stabilize before adding features.
- Product: trilingual Chinese-learning static PWA hosted on GitHub Pages.
- Stack: HTML, CSS, vanilla JavaScript, Web App Manifest, service worker, localStorage.
- Baseline: all public entry routes respond successfully; Pages deployment is healthy.
- Main risks: no regression gate, large inline-data HTML files, manual cache versioning, and partial first-visit offline coverage.
- Current maintenance task: add a zero-dependency static/PWA smoke gate and document the writing workbook as runtime-cached after its first online visit.
- Release blocker: the local GitHub CLI token lacks `workflow` scope; keep the verified branch local and request a fresh device approval only while the owner is present.
