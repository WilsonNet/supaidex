"""Rank Jitendex common entries and pick the seed vocabulary."""

from __future__ import annotations

import datetime as dt
import json
from collections import defaultdict

from .extract import parse_entry
from .paths import CACHE, CORE, FREQUENCY, SELECTION
from .source import load_lock, open_zip, read_index, term_bank_names
from .util import nfkc, read_json, write_json

ARCHAIC = (
    "old\u00a0kanji\u00a0form",
    "rarely\u00a0used\u00a0form",
    "obsolete\u00a0reading",
    "irregular\u00a0form",
    "ateji\u00a0form",
    "special\u00a0reading",
)


def _frequency(path=FREQUENCY) -> tuple[dict[str, int], dict[str, int], str]:
    if not path.exists():
        raise SystemExit(
            f"missing {path}; run the frequency task or provide a ranked list. "
            "See docs/frequency-source.md."
        )
    data = read_json(path)
    rows = data if isinstance(data, list) else data.get("entries", [])
    ranks: dict[str, int] = {}
    for item in rows:
        rank = int(item.get("rank") or 0)
        if rank <= 0:
            continue
        for key in (item.get("term"), item.get("reading")):
            if not key:
                continue
            normalized = nfkc(str(key)).strip()
            if normalized and (normalized not in ranks or rank < ranks[normalized]):
                ranks[normalized] = rank
    prefixes: dict[str, int] = {}
    for token, rank in ranks.items():
        for length in range(2, min(len(token), 7)):
            prefix = token[:length]
            if prefix not in prefixes or rank < prefixes[prefix]:
                prefixes[prefix] = rank
    source_name = "frequency.json"
    if isinstance(data, dict):
        source_name = str(data.get("source", source_name))
    elif rows:
        source_name = str(rows[0].get("source", source_name))
    return ranks, prefixes, source_name


def _rank(ranks: dict[str, int], prefixes: dict[str, int], term: str, reading: str) -> int | None:
    normalized_term = nfkc(term).strip()
    if normalized_term in ranks:
        return ranks[normalized_term]
    # A kana reading match is weaker than an exact headword match; without the penalty a
    # common particle reading (の, に, は) promotes every rare kanji with that reading.
    # Single-character headwords only match exactly for the same reason.
    if len(term) >= 2:
        normalized_reading = nfkc(reading).strip()
        if normalized_reading in ranks:
            return ranks[normalized_reading] + 5000
    best: int | None = None
    for source in (normalized_term, nfkc(reading).strip()):
        if len(source) < 2:
            continue
        for length in range(2, min(len(source), 7)):
            prefix = source[:length]
            rank = prefixes.get(prefix)
            if rank is not None:
                candidate = rank + 20000
                if best is None or candidate < best:
                    best = candidate
    return best


def _is_archaic(row: list) -> bool:
    tags = row[2] or ""
    return any(tag in tags for tag in ARCHAIC)


def _row_key(row: list, ranks: dict[str, int], prefixes: dict[str, int]) -> tuple:
    rank = _rank(ranks, prefixes, row[0], row[1])
    return (
        1 if _is_archaic(row) else 0,
        0 if "priority\u00a0form" in (row[2] or "") else 1,
        1 if rank is None else 0,
        rank or 10**9,
        -int(row[4] or 0),
        len(row[0]),
        row[0],
    )


def select(limit: int, only: set[str] | None = None) -> dict:
    ranks, prefixes, source_name = _frequency()
    core_terms: set[str] = set()
    if CORE.exists():
        core_terms = set(read_json(CORE).get("terms") or [])
    by_sequence: dict[int, list[list]] = defaultdict(list)
    with open_zip() as zip_file:
        index = read_index(zip_file)
        for name in term_bank_names(zip_file):
            for row in json.loads(zip_file.read(name).decode("utf-8")):
                is_only = bool(only) and (row[0] in only or row[1] in only)
                is_core = bool(core_terms) and (row[0] in core_terms or row[1] in core_terms)
                if not is_only and not is_core and "★" not in (row[2] or ""):
                    continue
                by_sequence[int(row[6])].append(row)

    ranked = []
    core_sequences: set[int] = set()
    for sequence, rows in by_sequence.items():
        rows = sorted(rows, key=lambda row: _row_key(row, ranks, prefixes))
        primary = rows[0]
        if not parse_entry(primary)["groups"]:
            continue
        if any(row[0] in core_terms or row[1] in core_terms for row in rows):
            core_sequences.add(sequence)
        rank = _rank(ranks, prefixes, primary[0], primary[1]) or 10**9
        ranked.append((rank, sequence, primary, rows))

    ranked.sort(key=lambda item: (item[0], item[1]))
    selected_core = [
        (rank, sequence, primary, rows)
        for rank, sequence, primary, rows in ranked
        if sequence in core_sequences
    ]
    selected_other = [
        (rank, sequence, primary, rows)
        for rank, sequence, primary, rows in ranked
        if sequence not in core_sequences
    ]
    budget = max(0, limit - len(selected_core))
    chosen_items = selected_core + selected_other[:budget]
    chosen_items.sort(key=lambda item: (item[0], item[1]))

    chosen = []
    for rank, sequence, primary, rows in chosen_items:
        selected_rows = [primary]
        for row in rows[1:]:
            if _is_archaic(row):
                continue
            if len(selected_rows) >= 3:
                break
            selected_rows.append(row)
        chosen.append(
            {
                "sequence": sequence,
                "term": primary[0],
                "reading": primary[1],
                "rank": None if rank == 10**9 else rank,
                "rows": [
                    {
                        "term": row[0],
                        "reading": row[1],
                        "def_tags": row[2] or "",
                        "rules": row[3] or "",
                        "score": int(row[4] or 0),
                        "term_tags": row[7] or "",
                    }
                    for row in selected_rows
                ],
            }
        )

    lock = load_lock()
    selection = {
        "created": dt.date.today().isoformat(),
        "source": {
            "title": index.get("title"),
            "revision": index.get("revision") or lock.get("revision"),
        },
        "limit": limit,
        "frequency_source": source_name,
        "entries": chosen,
    }

    cached_rows = {
        str(entry["sequence"]): by_sequence[entry["sequence"]]
        for entry in chosen
    }
    CACHE.mkdir(parents=True, exist_ok=True)
    write_json(CACHE / "selected-source.json", cached_rows, compact=True)
    write_json(SELECTION, selection)
    return selection


def summarize(selection: dict) -> None:
    entries = selection["entries"]
    rows = sum(len(entry["rows"]) for entry in entries)
    print(f"selected {len(entries)} sequences / {rows} rows")
    print(f"frequency: {selection.get('frequency_source')}")
    print("top 20:")
    for entry in entries[:20]:
        print(f"  {entry['term']}（{entry['reading']}） rank={entry.get('rank')} variants={len(entry['rows'])}")


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description="Select common Jitendex entries for the seed dictionary.")
    parser.add_argument("--limit", type=int, default=3000)
    parser.add_argument("--only", default="", help="comma-separated terms to select regardless of rank")
    args = parser.parse_args()
    only = {part.strip() for part in args.only.split(",") if part.strip()} or None
    summarize(select(args.limit, only))


if __name__ == "__main__":
    main()
