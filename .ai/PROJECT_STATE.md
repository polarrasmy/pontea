# Project state

Updated: 2026-07-18

- Status: keep and maintain; stabilize before adding features.
- Product: trilingual Chinese-learning static PWA hosted on GitHub Pages.
- Stack: HTML, CSS, vanilla JavaScript, Web App Manifest, service worker, localStorage.
- Baseline: all public entry routes respond successfully; Pages deployment is healthy.
- Main risks: large inline-data HTML files and partial first-visit offline coverage.
- Current maintenance task: cached routes now use stale-while-revalidate so changed learning pages refresh after an online visit without relying only on a manual cache-version bump; the runtime workbook link now has a 44px target.
- Cache: bumped to `pontea-v8` because cached `index.html` changed.
- Validation: static/PWA, Python, and service-worker syntax checks pass; a fresh `pontea-v8` install served the Arabic home and a precached Stories route after the server stopped, with English/French switching, 44px controls, and no 390px overflow.
- Release: GitHub CLI `workflow` scope is authorized; publish through the non-protected feature branch and Draft PR only.
- Next: verify runtime-only writing-workbook caching across its first online visit and the following offline visit without changing learning content.
