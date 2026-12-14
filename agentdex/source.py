"""Reading the pinned Jitendex source archive."""

from __future__ import annotations

import hashlib
import json
import os
import sys
import urllib.request
import zipfile
from collections.abc import Iterator
from pathlib import Path

from .paths import SOURCE_LOCK, SOURCE_ZIP
from .util import fmt_bytes, read_json

USER_AGENT = "AgentDex/0.1 (+https://github.com/WilsonNet/agentdex)"

BANK_RE = __import__("re").compile(r"^term_bank_(\d+)\.json$")


def load_lock() -> dict:
    if not SOURCE_LOCK.exists():
        raise SystemExit(f"missing {SOURCE_LOCK}; run `python -m agentdex.fetch_source --latest` once")
    return read_json(SOURCE_LOCK)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def source_zip() -> Path:
    if not SOURCE_ZIP.exists():
        raise SystemExit(f"missing {SOURCE_ZIP}; run `python -m agentdex.fetch_source`")
    return SOURCE_ZIP


def download(url: str, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(".part")
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request) as response, tmp.open("wb") as fh:
        total = int(response.headers.get("Content-Length") or 0)
        copied = 0
        while True:
            chunk = response.read(1024 * 1024)
            if not chunk:
                break
            fh.write(chunk)
            copied += len(chunk)
            if total:
                print(f"\r  {fmt_bytes(copied)} / {fmt_bytes(total)}", end="", file=sys.stderr)
    print(file=sys.stderr)
    tmp.replace(dest)


def fetch_latest() -> dict:
    """Resolve the latest GitHub release asset and pin it."""
    api = "https://api.github.com/repos/stephenmk/stephenmk.github.io/releases/latest"
    request = urllib.request.Request(api, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request) as response:
        release = json.load(response)
    asset = next((a for a in release["assets"] if a["name"] == "jitendex-yomitan.zip"), None)
    if asset is None:
        raise SystemExit("latest Jitendex release has no jitendex-yomitan.zip asset")
    return {
        "url": asset["browser_download_url"],
        "title": "Jitendex.org",
        "revision": release["tag_name"],
    }


def fetch(url: str, expected_sha256: str | None = None) -> Path:
    if SOURCE_ZIP.exists():
        actual = sha256(SOURCE_ZIP)
        if expected_sha256 is None or actual == expected_sha256:
            print(f"source already present: {SOURCE_ZIP} ({fmt_bytes(SOURCE_ZIP.stat().st_size)})")
            return SOURCE_ZIP
        print("source hash mismatch, downloading again", file=sys.stderr)
    print(f"downloading {url}")
    download(url, SOURCE_ZIP)
    actual = sha256(SOURCE_ZIP)
    if expected_sha256 and actual != expected_sha256:
        SOURCE_ZIP.unlink(missing_ok=True)
        raise SystemExit(f"sha256 mismatch: expected {expected_sha256}, got {actual}")
    print(f"source ready: {SOURCE_ZIP} ({fmt_bytes(SOURCE_ZIP.stat().st_size)}, sha256 {actual})")
    return SOURCE_ZIP


def open_zip() -> zipfile.ZipFile:
    return zipfile.ZipFile(source_zip())


def read_index(zip_file: zipfile.ZipFile) -> dict:
    return json.loads(zip_file.read("index.json").decode("utf-8"))


def read_styles(zip_file: zipfile.ZipFile) -> str:
    try:
        return zip_file.read("styles.css").decode("utf-8")
    except KeyError:
        return ""


def read_tag_bank(zip_file: zipfile.ZipFile) -> list:
    rows: list = []
    names = sorted(
        (n for n in zip_file.namelist() if n.startswith("tag_bank_") and n.endswith(".json")),
        key=lambda n: int(n.split("_")[-1].split(".")[0]),
    )
    for name in names:
        rows.extend(json.loads(zip_file.read(name).decode("utf-8")))
    return rows


def term_bank_names(zip_file: zipfile.ZipFile) -> list[str]:
    names = []
    for name in zip_file.namelist():
        match = BANK_RE.match(name)
        if match:
            names.append((int(match.group(1)), name))
    return [name for _, name in sorted(names)]


def iter_rows(zip_file: zipfile.ZipFile) -> Iterator[list]:
    for name in term_bank_names(zip_file):
        for row in json.loads(zip_file.read(name).decode("utf-8")):
            yield row


def collect_rows(sequences: set[int]) -> dict[int, list[list]]:
    """One streaming pass over the source, keeping only the requested sequences."""
    found: dict[int, list[list]] = {seq: [] for seq in sequences}
    with open_zip() as zip_file:
        for row in iter_rows(zip_file):
            seq = int(row[6])
            if seq in found:
                found[seq].append(row)
    missing = [seq for seq, rows in found.items() if not rows]
    if missing:
        raise SystemExit(f"source is missing {len(missing)} sequences, first: {missing[:5]}")
    return found


def find_row(sequence: int, term: str, reading: str) -> list:
    with open_zip() as zip_file:
        for row in iter_rows(zip_file):
            if int(row[6]) == sequence and row[0] == term and row[1] == reading:
                return row
    raise SystemExit(f"source row not found: {term} / {reading} / seq {sequence}")


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description="Download the pinned Jitendex source archive.")
    parser.add_argument("--latest", action="store_true", help="resolve and pin the latest release")
    args = parser.parse_args()

    if args.latest:
        info = fetch_latest()
        print(f"latest: {info['title']} {info['revision']}")
        print(f"url: {info['url']}")
        if input("download and pin this release? [y/N] ").lower() != "y":
            raise SystemExit("aborted")
        fetch(info["url"])
        lock = {
            "url": info["url"],
            "sha256": sha256(SOURCE_ZIP),
            "title": info["title"],
            "revision": info["revision"],
        }
        SOURCE_LOCK.write_text(json.dumps(lock, indent=2) + "\n", encoding="utf-8")
        print(f"pinned {SOURCE_LOCK}")
        return

    lock = load_lock()
    fetch(lock["url"], lock.get("sha256"))
    with open_zip() as zip_file:
        index = read_index(zip_file)
    print(f"source title: {index.get('title')} revision {index.get('revision')}")


if __name__ == "__main__":
    main()
