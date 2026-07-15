# Project state

Updated: 2026-07-15

- Status: keep and maintain; stabilize before adding features.
- Product: trilingual Chinese-learning static PWA hosted on GitHub Pages.
- Stack: HTML, CSS, vanilla JavaScript, Web App Manifest, service worker, localStorage.
- Baseline: all public entry routes respond successfully; Pages deployment is healthy.
- Main risks: no regression gate, large inline-data HTML files, manual cache versioning, and partial first-visit offline coverage.
- Current maintenance task: static/PWA smoke gate completed; the writing workbook is documented and tested as runtime-cached after its first online visit.
- Release: GitHub CLI `workflow` scope is authorized; publish through the non-protected feature branch and Draft PR only.
- Next: review the service worker fallback behavior for failed non-navigation requests without refactoring learning content.
