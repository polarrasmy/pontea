# Repository instructions

- Pontea is a dependency-free static PWA; avoid introducing a build system without a clear product need.
- Preserve Arabic, English, and French copy and directionality.
- Treat existing `localStorage` keys as a compatibility contract.
- Keep the service-worker offline policy aligned with links in `index.html`.
- Run `python3 scripts/check_static.py` before committing.
- Use pull requests for changes; do not push directly to `main`.
- Do not commit credentials, generated caches, or operating-system metadata.
