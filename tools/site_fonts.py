#!/usr/bin/env python3
"""Fetch and self-host the Japanese web fonts used by the Supaidex site.

Google Fonts serves Japanese fonts as many unicode-range woff2 slices; the browser only
downloads slices covering glyphs on the page. This script fetches the CSS and slices into
site/public/fonts/ (gitignored) so the deployed GitHub Pages site has no third-party font
requests. Run from anywhere; idempotent unless --force is passed.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "site" / "public" / "fonts"
FAMILIES = (
    "Shippori+Mincho+B1:wght@700",
    "Zen+Kaku+Gothic+New:wght@400;500;700",
)
CSS_URL = (
    "https://fonts.googleapis.com/css2?"
    + "&".join(f"family={family}" for family in FAMILIES)
    + "&display=swap"
)
UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
)


def fetch(url: str, ua: str = UA) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": ua})
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    css_path = OUT / "fonts.css"
    if css_path.exists() and not args.force:
        print("fonts already present:", css_path)
        return
    css = fetch(CSS_URL).decode("utf-8")
    blocks = re.findall(r"@font-face\s*\{[^}]*\}", css)
    if not blocks:
        raise SystemExit("no @font-face blocks returned by Google Fonts")
    urls: list[str] = []
    for block in blocks:
        match = re.search(r"url\((https://[^)]+)\)", block)
        if match and match.group(1) not in urls:
            urls.append(match.group(1))
    print(f"font slices: {len(urls)}; downloading...", flush=True)

    def download(url: str) -> str:
        name = url.rsplit("/", 1)[-1]
        target = OUT / name
        if not target.exists() or args.force:
            target.write_bytes(fetch(url))
        return url

    with concurrent.futures.ThreadPoolExecutor(max_workers=16) as pool:
        list(pool.map(download, urls))
    rewritten = css
    for url in urls:
        name = url.rsplit("/", 1)[-1]
        rewritten = rewritten.replace(url, name)
    css_path.write_text(rewritten, encoding="utf-8")
    total = sum((OUT / url.rsplit("/", 1)[-1]).stat().st_size for url in urls)
    print(f"wrote {css_path} with {len(urls)} slices ({total/1e6:.1f} MB)")


if __name__ == "__main__":
    main()
