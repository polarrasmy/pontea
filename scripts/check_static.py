#!/usr/bin/env python3
"""Zero-dependency static and PWA smoke checks for Pontea."""

from __future__ import annotations

import argparse
import http.server
import json
import re
import threading
import urllib.error
import urllib.request
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit


class IndexParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.references: list[tuple[str, str, str | None]] = []
        self.page_links: list[tuple[str, str | None, dict[str, str | None]]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        offline = values.get("data-offline")
        for attribute in ("href", "src"):
            value = values.get(attribute)
            if value:
                self.references.append((tag, value, offline))
                if tag == "a" and attribute == "href":
                    self.page_links.append((value, offline, values))


def local_path(url: str) -> str | None:
    parts = urlsplit(url)
    if parts.scheme or parts.netloc or url.startswith(("#", "mailto:", "tel:", "data:")):
        return None
    path = unquote(parts.path).lstrip("/")
    if path in ("", ".", "./"):
        return "index.html"
    if path.endswith("/"):
        path += "index.html"
    if ".." in Path(path).parts:
        raise ValueError(f"path traversal is not allowed: {url}")
    return path.removeprefix("./")


def content_type_ok(path: str, content_type: str) -> bool:
    media_type = content_type.split(";", 1)[0].strip().lower()
    suffix = Path(path).suffix.lower()
    expected = {
        ".html": {"text/html"},
        ".json": {"application/json"},
        ".js": {"text/javascript", "application/javascript"},
        ".png": {"image/png"},
    }
    return suffix not in expected or media_type in expected[suffix]


def check(root: Path) -> list[str]:
    errors: list[str] = []
    index_path = root / "index.html"
    manifest_path = root / "manifest.json"
    worker_path = root / "sw.js"

    for required in (index_path, manifest_path, worker_path):
        if not required.is_file():
            errors.append(f"missing required file: {required.relative_to(root)}")
    if errors:
        return errors

    parser = IndexParser()
    parser.feed(index_path.read_text(encoding="utf-8"))

    index_refs: set[str] = set()
    for tag, url, _offline in parser.references:
        try:
            path = local_path(url)
        except ValueError as exc:
            errors.append(f"index {tag}: {exc}")
            continue
        if path is None:
            continue
        index_refs.add(path)
        if not (root / path).is_file():
            errors.append(f"index {tag} references missing local file: {url}")

    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as exc:
        errors.append(f"invalid manifest.json: {exc}")
        return errors

    manifest_refs: set[str] = set()
    start_url = manifest.get("start_url")
    if not isinstance(start_url, str) or not start_url:
        errors.append("manifest start_url must be a non-empty string")
    else:
        try:
            start_path = local_path(start_url)
        except ValueError as exc:
            errors.append(f"manifest start_url: {exc}")
        else:
            if start_path is None:
                errors.append("manifest start_url must be local")
            else:
                manifest_refs.add(start_path)
                if not (root / start_path).is_file():
                    errors.append(f"manifest start_url is missing: {start_url}")

    icons = manifest.get("icons")
    if not isinstance(icons, list) or not icons:
        errors.append("manifest icons must be a non-empty list")
    else:
        for position, icon in enumerate(icons):
            src = icon.get("src") if isinstance(icon, dict) else None
            if not isinstance(src, str) or not src:
                errors.append(f"manifest icon {position} has no src")
                continue
            try:
                icon_path = local_path(src)
            except ValueError as exc:
                errors.append(f"manifest icon {position}: {exc}")
                continue
            if icon_path is None:
                errors.append(f"manifest icon {position} must be local: {src}")
                continue
            manifest_refs.add(icon_path)
            if not (root / icon_path).is_file():
                errors.append(f"manifest icon is missing: {src}")

    worker = worker_path.read_text(encoding="utf-8")
    if not re.search(
        r'if\s*\(\s*e\.request\.mode\s*===\s*["\']navigate["\']\s*\)'
        r'\s*return\s+caches\.match\(\s*["\']\./index\.html["\']\s*\)',
        worker,
    ):
        errors.append("sw.js must limit the index fallback to navigation requests")
    if len(re.findall(r'caches\.match\(\s*["\']\./index\.html["\']\s*\)', worker)) != 1:
        errors.append("sw.js must declare exactly one guarded index fallback")
    if not re.search(
        r'response\.status\s*===\s*200\s*\|\|\s*response\.type\s*===\s*["\']opaque["\']',
        worker,
    ):
        errors.append("sw.js must not runtime-cache failed HTTP responses")
    if not re.search(r'\bvar\s+refresh\s*=\s*fetch\(e\.request\)', worker):
        errors.append("sw.js must start one network refresh for GET requests")
    if not re.search(r'e\.waitUntil\(refresh\.catch\(function\(\)\{\}\)\)', worker):
        errors.append("sw.js must keep background cache refreshes alive")
    if not re.search(r'if\s*\(cached\)\s*return\s+cached\s*;\s*return\s+refresh\.catch', worker):
        errors.append("sw.js must serve cached responses while refreshing them")
    match = re.search(r"\bconst\s+A\s*=\s*(\[.*?\])\s*;", worker, re.DOTALL)
    if not match:
        errors.append("sw.js must declare its precache list as const A=[...]")
        return errors
    try:
        raw_precache = json.loads(match.group(1))
    except json.JSONDecodeError as exc:
        errors.append(f"sw.js precache list is not valid JSON: {exc}")
        return errors
    if not isinstance(raw_precache, list) or not all(isinstance(item, str) for item in raw_precache):
        errors.append("sw.js precache list must contain only strings")
        return errors

    precache: list[str] = []
    for url in raw_precache:
        try:
            path = local_path(url)
        except ValueError as exc:
            errors.append(f"sw.js precache: {exc}")
            continue
        if path is None:
            errors.append(f"sw.js precache entry must be local: {url}")
            continue
        precache.append(path)
        if not (root / path).is_file():
            errors.append(f"sw.js precache entry is missing: {url}")

    duplicates = sorted(url for url, count in Counter(raw_precache).items() if count > 1)
    if duplicates:
        errors.append(f"sw.js has duplicate precache entries: {', '.join(duplicates)}")

    precache_set = set(precache)
    runtime_message_markers = {
        "data-ar": "أول مرة",
        "data-en": "once",
        "data-fr": "première",
    }
    for url, offline, attrs in parser.page_links:
        path = local_path(url)
        if path is None or Path(path).suffix.lower() != ".html":
            continue
        if path not in precache_set and offline != "runtime":
            errors.append(
                f"index page {url} is neither precached nor marked data-offline=\"runtime\""
            )
        if offline not in (None, "runtime"):
            errors.append(f"index page {url} has unsupported data-offline value: {offline}")
        if offline == "runtime":
            for attribute, marker in runtime_message_markers.items():
                message = attrs.get(attribute) or ""
                if marker.casefold() not in message.casefold():
                    errors.append(
                        f"runtime-only page {url} must explain its first online visit in {attribute}"
                    )

    routes = sorted(index_refs | manifest_refs | precache_set | {"sw.js"})
    class QuietHandler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *args: object, **kwargs: object) -> None:
            super().__init__(*args, directory=str(root), **kwargs)

        def log_message(self, _format: str, *_args: object) -> None:
            pass

    with http.server.ThreadingHTTPServer(("127.0.0.1", 0), QuietHandler) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            base = f"http://127.0.0.1:{server.server_port}/"
            for path in routes:
                try:
                    with urllib.request.urlopen(base + path, timeout=10) as response:
                        if response.status != 200:
                            errors.append(f"HTTP {response.status} for {path}")
                        content_type = response.headers.get("Content-Type", "")
                        if not content_type_ok(path, content_type):
                            errors.append(f"wrong Content-Type for {path}: {content_type or '(missing)'}")
                        if not response.read():
                            errors.append(f"empty HTTP response for {path}")
                except (urllib.error.URLError, TimeoutError) as exc:
                    errors.append(f"HTTP request failed for {path}: {exc}")
        finally:
            server.shutdown()
            thread.join(timeout=5)

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parents[1],
        help="repository root (defaults to the parent of scripts/)",
    )
    args = parser.parse_args()
    root = args.root.resolve()
    errors = check(root)
    if errors:
        print(f"Static/PWA smoke failed with {len(errors)} error(s):")
        for error in errors:
            print(f"- {error}")
        return 1
    print("Static/PWA smoke passed: local references, manifest, precache, offline policy, and HTTP routes are valid.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
