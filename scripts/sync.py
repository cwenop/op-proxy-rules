#!/usr/bin/env python3
"""Sync upstream Clash/Mihomo and Quantumult X rulesets & regular rewrites into this repo.

Features:
- Retries with backoff + automatic fallback mirror URLs
- Rejects HTML error pages (e.g. Varnish 503 / GitHub 404) so cached files are never corrupted
- Strips Chrome Variations/update domains from Unbreak/Direct lists so Ask Gemini region detection works consistently
"""

from __future__ import annotations

import json
import pathlib
import sys
import time
import urllib.error
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
MANIFEST_PATH = ROOT / "sources.json"
USER_AGENT = "op-proxy-rules-sync/1.0 (+https://github.com/cwenop/op-proxy-rules)"
TIMEOUT_SEC = 25
RETRIES_PER_URL = 2


def looks_like_error_payload(data: bytes, is_binary: bool) -> bool:
    if not data:
        return True
    head = data[:512].lstrip().lower()
    if is_binary:
        if len(data) < 256:
            return True
        if head.startswith((b"<!doctype", b"<html", b"<?xml", b"404:")):
            return True
        return False
    if head.startswith((b"<!doctype", b"<html", b"<?xml")):
        return True
    if head.startswith(b"404: not found") or b"503 backend.max_conn" in head:
        return True
    return False


def fetch_url(url: str, is_binary: bool) -> bytes:
    last_err: Exception | None = None
    for attempt in range(1, RETRIES_PER_URL + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=TIMEOUT_SEC) as resp:
                if getattr(resp, "status", 200) >= 400:
                    raise RuntimeError(f"HTTP {resp.status}")
                data = resp.read()
                if looks_like_error_payload(data, is_binary):
                    raise RuntimeError("Received empty or HTML/error payload")
                return data
        except Exception as exc:  # noqa: BLE001
            last_err = exc
            if attempt < RETRIES_PER_URL:
                time.sleep(1.5 * attempt)
    raise RuntimeError(f"Failed to fetch {url}: {last_err}")


def strip_chrome_domains(text: str, domains: list[str]) -> tuple[str, int]:
    removed = 0
    out_lines: list[str] = []
    lower_domains = [d.lower() for d in domains]
    for line in text.splitlines():
        stripped = line.strip()
        low = stripped.lower()
        if stripped and not stripped.startswith(("#", ";")) and any(d in low for d in lower_domains):
            out_lines.append(f"# [auto-stripped by op-proxy-rules] {line}")
            removed += 1
        else:
            out_lines.append(line)
    trailing = "\n" if text.endswith("\n") else ""
    return "\n".join(out_lines) + trailing, removed


def main() -> int:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    strip_domains: list[str] = manifest.get("unbreak_strip_domains", [])
    sources: list[dict] = manifest["sources"]

    ok_count = 0
    fail_list: list[tuple[str, str]] = []

    for item in sources:
        dest = ROOT / item["dest"]
        is_binary = bool(item.get("binary", False))
        urls = [item["url"], *item.get("fallback_urls", [])]

        data: bytes | None = None
        errors: list[str] = []
        used_url = ""
        for u in urls:
            try:
                data = fetch_url(u, is_binary)
                used_url = u
                break
            except Exception as exc:  # noqa: BLE001
                errors.append(str(exc))

        if data is None:
            msg = " | ".join(errors)
            print(f"[WARN] Skipped {item['dest']}: {msg}", file=sys.stderr)
            fail_list.append((item["dest"], msg))
            continue

        dest.parent.mkdir(parents=True, exist_ok=True)
        if is_binary:
            dest.write_bytes(data)
            print(f"[OK]   {item['dest']} ({len(data)} bytes binary) <- {used_url}")
        else:
            text = data.decode("utf-8", errors="replace").replace("\r\n", "\n")
            stripped_n = 0
            if item.get("strip_unbreak_chrome"):
                text, stripped_n = strip_chrome_domains(text, strip_domains)
            dest.write_text(text, encoding="utf-8", newline="\n")
            extra = f", stripped {stripped_n} Chrome rule(s)" if stripped_n else ""
            print(f"[OK]   {item['dest']} ({len(text.splitlines())} lines{extra}) <- {used_url}")
        ok_count += 1

    print(f"\nSummary: {ok_count}/{len(sources)} succeeded, {len(fail_list)} failed.")
    if fail_list:
        for d, err in fail_list:
            print(f"  FAILED: {d} -> {err}", file=sys.stderr)
    # Fail workflow only if more than 20% failed or any file failed without an existing cached copy
    hard_failures = [d for d, _ in fail_list if not (ROOT / d).exists()]
    if hard_failures or (len(fail_list) > max(3, len(sources) // 5)):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
