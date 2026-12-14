#!/usr/bin/env python3
"""Create generation batches that exclude already-generated sequences."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BATCHES = ROOT / "data" / "batches"
GENERATED = ROOT / "data" / "generated"
TODO = ROOT / "data" / "todo"


def main() -> None:
    done: set[int] = set()
    for path in GENERATED.glob("*.json"):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            continue
        for entry in data.get("entries", []):
            if isinstance(entry, dict) and "sequence" in entry:
                done.add(int(entry["sequence"]))

    TODO.mkdir(parents=True, exist_ok=True)
    for old in TODO.glob("*.json"):
        old.unlink()

    index = {"done": len(done), "batches": []}
    for path in sorted(BATCHES.glob("batch-*.json")):
        payload = json.loads(path.read_text(encoding="utf-8"))
        entries = [entry for entry in payload["entries"] if int(entry["sequence"]) not in done]
        if not entries:
            continue
        out = TODO / path.name
        out.write_text(
            json.dumps({**payload, "entries": entries}, ensure_ascii=False, indent=1) + "\n",
            encoding="utf-8",
        )
        index["batches"].append(
            {"batch": path.stem, "entries": len(entries), "sequences": [int(e["sequence"]) for e in entries]}
        )
    (TODO / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    total = sum(batch["entries"] for batch in index["batches"])
    print(f"{len(index['batches'])} todo batches, {total} entries ({len(done)} already generated)")


if __name__ == "__main__":
    main()
