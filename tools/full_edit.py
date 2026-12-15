#!/usr/bin/env python3
"""Patch full-port definitions directly in data/full/definitions.jsonl.gz.

The committed full-port source of truth is data/full/definitions.jsonl.gz. When the
gitignored generated batch files are unavailable, use this tool to edit an entry:

    python tools/full_edit.py --show 1514320
    python tools/full_edit.py --set-defs 1514320 --sense 1 '["足を交互に動かして、地面を進む。"]'
    python tools/full_edit.py --patch /tmp/fixes.json

Patch JSON shape:
    {"updates": [
      {"sequence": 1514320, "sense": 1,
       "fields": {"defs": ["..."], "notes": [], "info": [], "xrefs": [], "antonyms": [],
                  "example_ja": null, "example_paraphrases": []}}
    ]}

`sense` is 1-based. Only listed fields change. After editing, rebuild and validate:
    python tools/full_port.py build --date 2026-12-15
    python -m supaidex.validate dist/supaidex-full.zip --full
    python tools/full_repair.py
"""

from __future__ import annotations

import argparse
import gzip
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
DEFS = DATA / "full" / "definitions.jsonl.gz"
FIELDS = ("defs", "notes", "example_ja", "example_paraphrases", "info", "xrefs", "antonyms")


def load() -> dict[int, dict]:
    entries: dict[int, dict] = {}
    with gzip.open(DEFS, "rt", encoding="utf-8") as fh:
        for line in fh:
            entry = json.loads(line)
            entries[int(entry["sequence"])] = entry
    return entries


def save(entries: dict[int, dict]) -> None:
    tmp = DEFS.with_suffix(".gz.tmp")
    with gzip.open(tmp, "wt", encoding="utf-8") as fh:
        for sequence in sorted(entries):
            fh.write(json.dumps(entries[sequence], ensure_ascii=False, separators=(",", ":")))
            fh.write("\n")
    tmp.replace(DEFS)


def validate_fields(sense: dict, label: str) -> None:
    defs = sense.get("defs")
    if not isinstance(defs, list) or not 1 <= len(defs) <= 3:
        raise SystemExit(f"{label}: defs must be 1-3 strings")
    for line in defs:
        if not isinstance(line, str) or not line.strip() or len(line) > 60:
            raise SystemExit(f"{label}: bad def line {line!r} (must be non-empty <=60 chars)")
    for key in ("notes", "info", "xrefs", "antonyms", "example_paraphrases"):
        value = sense.get(key)
        if not isinstance(value, list) or any(not isinstance(item, str) or not item.strip() for item in value):
            raise SystemExit(f"{label}: {key} must be a list of non-empty strings")
    example = sense.get("example_ja")
    if example is not None and (not isinstance(example, str) or not example.strip()):
        raise SystemExit(f"{label}: example_ja must be null or a non-empty string")


def apply_update(entries: dict[int, dict], update: dict) -> None:
    sequence = int(update["sequence"])
    entry = entries.get(sequence)
    if entry is None:
        raise SystemExit(f"unknown sequence {sequence}")
    sense_number = int(update.get("sense", 1))
    if not 1 <= sense_number <= len(entry["senses"]):
        raise SystemExit(f"sequence {sequence}: no sense {sense_number}")
    fields = update.get("fields") or {}
    unknown = set(fields) - set(FIELDS)
    if unknown:
        raise SystemExit(f"sequence {sequence}: unknown fields {sorted(unknown)}")
    sense = entry["senses"][sense_number - 1]
    sense.update(fields)
    validate_fields(sense, f"sequence {sequence} sense {sense_number}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Patch committed full-port definitions.")
    parser.add_argument("--show", type=int, help="print one sequence as JSON and exit")
    parser.add_argument("--patch", help="JSON file with an updates list")
    parser.add_argument("--set-defs", nargs=2, metavar=("SEQUENCE", "JSON_LIST"), help="replace defs for one sense")
    parser.add_argument("--sense", type=int, default=1, help="1-based sense for --set-defs (default 1)")
    args = parser.parse_args()

    entries = load()
    if args.show is not None:
        entry = entries.get(args.show)
        if entry is None:
            raise SystemExit(f"unknown sequence {args.show}")
        print(json.dumps(entry, ensure_ascii=False, indent=1))
        return
    updates: list[dict] = []
    if args.patch:
        updates.extend(json.loads(Path(args.patch).read_text(encoding="utf-8")).get("updates", []))
    if args.set_defs:
        sequence = int(args.set_defs[0])
        defs = json.loads(args.set_defs[1])
        updates.append({"sequence": sequence, "sense": args.sense, "fields": {"defs": defs}})
    if not updates:
        raise SystemExit("nothing to do: pass --show, --patch, or --set-defs")
    for update in updates:
        apply_update(entries, update)
    save(entries)
    print(f"updated {len(updates)} senses in {DEFS}; rebuild with tools/full_port.py build")


if __name__ == "__main__":
    main()
