# Project loop

Keep Pontea a dependency-free static PWA unless a product need justifies a build step.

For each change:

1. Preserve the Arabic, English, and French experience.
2. Keep user progress backward-compatible in `localStorage`.
3. Update the service-worker cache version when cached content changes.
4. Run `python3 scripts/check_static.py`.
5. Smoke-test the affected page at mobile width and offline when applicable.
6. Deploy through a pull request; do not push directly to `main`.
