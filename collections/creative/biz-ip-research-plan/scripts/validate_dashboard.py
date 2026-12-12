#!/usr/bin/env python3
"""Validate a standalone 5-Tab biz-ip-research-plan Generative UI HTML dashboard."""

import os
import re
import subprocess
import sys
import tempfile


ALLOWLIST_CDN = "https://www.gstatic.com/antigravity/web/dev/tailwindcss.min.js"
FORBIDDEN_TOKENS = [
    ":root",
    "var(--vscode-",
    "var(--app-",
    "bg-white",
    "bg-black",
    "text-white",
    "text-black",
    "bg-slate-",
    "bg-gray-",
    "text-gray-",
    "text-slate-",
    "100vh",
    "h-screen",
    "min-h-screen",
]


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python3 validate_dashboard.py <path-to-dashboard.html>")
        return 2

    path = sys.argv[1]
    if not os.path.isfile(path):
        print(f"FAIL: File not found: {path}")
        return 1

    with open(path, encoding="utf-8") as f:
        html = f.read()

    # 1. Inline JS syntax validation via node --check
    scripts = re.findall(r"<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>", html, flags=re.S | re.I)
    if not scripts:
        print("FAIL: No inline <script> found.")
        return 1

    for idx, code in enumerate(scripts, 1):
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as tmp:
            tmp.write(code)
            tmp_path = tmp.name
        try:
            res = subprocess.run(["node", "--check", tmp_path], capture_output=True, text=True)
            if res.returncode != 0:
                print(f"FAIL: JS syntax error in inline script #{idx}:\n{res.stderr}")
                return 1
        finally:
            os.remove(tmp_path)
    print(f"PASS: Inline JS syntax check ({len(scripts)} script block(s))")

    # 2. External <script src> and <link href> allowlist check (allows <a href> citations)
    ext_assets = re.findall(r"<(?:script|link)\b[^>]+(?:src|href)=[\"'](https?://[^\"']+)[\"']", html, flags=re.I)
    bad_assets = [u for u in ext_assets if u != ALLOWLIST_CDN]
    if bad_assets or ALLOWLIST_CDN not in ext_assets:
        print(f"FAIL: External assets check failed. Found={ext_assets}, bad={bad_assets}")
        return 1
    print("PASS: External asset allowlist check")

    # 3. Forbidden hardcoded color / viewport / theme tokens
    hits = [tok for tok in FORBIDDEN_TOKENS if tok in html]
    if hits:
        print(f"FAIL: Forbidden tokens found: {hits}")
        return 1
    print("PASS: Semantic theme & viewport token check")

    # 4. 5-Tab & collapsible sources structure check
    tab_btns = re.findall(r'data-tab-btn=["\']([^"\']+)["\']', html)
    tab_panels = re.findall(r'data-tab-panel=["\']([^"\']+)["\']', html)
    if len(tab_btns) < 5 or set(tab_btns) != set(tab_panels):
        print(f"FAIL: Tab mismatch or <5 tabs. btns={tab_btns}, panels={tab_panels}")
        return 1
    print(f"PASS: 5-Tab structure check ({len(tab_btns)} tabs: {', '.join(tab_btns)})")

    details_count = len(re.findall(r"<details\b", html, flags=re.I))
    if details_count < 3:
        print(f"FAIL: Expected >=3 collapsible <details> source blocks, found {details_count}")
        return 1
    print(f"PASS: Collapsible <details> source blocks ({details_count} blocks)")

    print("ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
