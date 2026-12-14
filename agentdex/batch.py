"""Split the selection into generation batches."""

from __future__ import annotations

import datetime as dt
import json

from .extract import batch_entry, parse_entry
from .paths import BATCHES, CACHE, SELECTION
from .source import collect_rows
from .util import read_json, write_json

MAX_CHARS = 24_000
MAX_ENTRIES = 80


def _rows(selection: dict) -> dict[int, list[list]]:
    cache = CACHE / "selected-source.json"
    if cache.exists():
        data = read_json(cache)
        return {int(key): value for key, value in data.items()}
    return collect_rows({int(entry["sequence"]) for entry in selection["entries"]})


def build_batches() -> list[dict]:
    selection = read_json(SELECTION)
    source_rows = _rows(selection)
    entries = []
    skipped = []
    for entry in selection["entries"]:
        rows = source_rows[entry["sequence"]]
        primary = next(
            (row for row in rows if row[0] == entry["term"] and row[1] == entry["reading"]),
            rows[0],
        )
        model = parse_entry(primary)
        if not model["groups"]:
            skipped.append(entry["term"])
            continue
        variants = sorted(
            {
                f"{row[0]}（{row[1]}）"
                for row in rows
                if (row[0], row[1]) != (primary[0], primary[1])
            }
        )
        entries.append(batch_entry(model, variants))

    batches = []
    current: list[dict] = []
    current_chars = 0
    for entry in entries:
        size = len(json.dumps(entry, ensure_ascii=False))
        if current and (current_chars + size > MAX_CHARS or len(current) >= MAX_ENTRIES):
            batches.append(current)
            current = []
            current_chars = 0
        current.append(entry)
        current_chars += size
    if current:
        batches.append(current)

    for old in BATCHES.glob("batch-*.json"):
        old.unlink()

    index = {
        "created": dt.date.today().isoformat(),
        "source": selection.get("source"),
        "batches": [],
    }
    for number, batch_entries in enumerate(batches, start=1):
        name = f"batch-{number:03d}"
        payload = {
            "batch": name,
            "source": selection.get("source"),
            "entries": batch_entries,
        }
        write_json(BATCHES / f"{name}.json", payload)
        index["batches"].append(
            {
                "batch": name,
                "entries": len(batch_entries),
                "sequences": [entry["sequence"] for entry in batch_entries],
                "chars": len(json.dumps(payload, ensure_ascii=False)),
            }
        )
    write_json(BATCHES / "index.json", index)
    if skipped:
        print(f"skipped {len(skipped)} entries with no senses: {', '.join(skipped[:10])}")
    print(f"wrote {len(batches)} batches / {len(entries)} entries to {BATCHES}")
    return index["batches"]


def main() -> None:
    build_batches()


if __name__ == "__main__":
    main()
