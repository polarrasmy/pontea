# Project state

Updated: 2026-07-16

- Status: keep and maintain; stabilize before adding features.
- Product: trilingual Chinese-learning static PWA hosted on GitHub Pages.
- Stack: HTML, CSS, vanilla JavaScript, Web App Manifest, service worker, localStorage.
- Baseline: all public entry routes respond successfully; Pages deployment is healthy.
- Main risks: no regression gate, large inline-data HTML files, manual cache versioning, and partial first-visit offline coverage.
- Current maintenance task: failed non-navigation requests now remain network errors instead of incorrectly receiving the HTML shell; only navigation requests use the offline page fallback.
- Validation: static/PWA, Python syntax, and service-worker syntax gates pass; a 390px browser served the complete home route after the server stopped, preserved all language directions, and exposed 44px language controls without overflow.
- Release: GitHub CLI `workflow` scope is authorized; publish through the non-protected feature branch and Draft PR only.
- Next: verify first-visit offline messaging for the runtime-only writing workbook without refactoring learning content.
