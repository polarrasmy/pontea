# Project state

Updated: 2026-07-18

- Status: keep and maintain; stabilize before adding features.
- Product: trilingual Chinese-learning static PWA hosted on GitHub Pages.
- Stack: HTML, CSS, vanilla JavaScript, Web App Manifest, service worker, localStorage.
- Baseline: all public entry routes respond successfully; Pages deployment is healthy.
- Main risks: large inline-data HTML files, manual cache versioning, and partial first-visit offline coverage.
- Current maintenance task: enforce clear Arabic, English, and French first-online-visit messaging for runtime-only learning pages.
- Validation: static/PWA gate covers the runtime-only message contract; parent PR checks cover Python/service-worker syntax and a real 390px offline smoke.
- Release: GitHub CLI `workflow` scope is authorized; publish through the non-protected feature branch and Draft PR only.
- Next: reduce manual service-worker cache-version drift without refactoring learning content.
