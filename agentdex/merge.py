"""Merge generated batch outputs into one definitions file."""

from __future__ import annotations

import datetime as dt
import re

from .paths import BATCHES, DEFINITIONS, GENERATED, SELECTION
from .util import read_json, write_json

MAX_DEFS = 3
MAX_DEF_LEN = 60
LATIN_RE = re.compile(r"[a-z]{2,}")


def _entries(path) -> list[dict]:
    data = read_json(path)
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        return data.get("entries") or []
    return []


def _source_senses() -> dict[int, list[dict]]:
    result: dict[int, list[dict]] = {}
    for path in sorted(BATCHES.glob("batch-*.json")):
        for entry in read_json(path).get("entries", []):
            result[int(entry["sequence"])] = entry["senses"]
    return result


def merge() -> dict:
    selection = read_json(SELECTION)
    order = {int(entry["sequence"]): i for i, entry in enumerate(selection["entries"])}
    by_term = {entry["term"]: int(entry["sequence"]) for entry in selection["entries"]}
    source_senses = _source_senses()

    merged: dict[int, dict] = {}
    errors: list[str] = []
    for path in sorted(GENERATED.glob("*.json")):
        if path.name.startswith("."):
            continue
        try:
            entries = _entries(path)
        except Exception as exc:  # noqa: BLE001 - report the file, keep merging
            errors.append(f"{path.name}: cannot parse JSON: {exc}")
            continue
        for entry in entries:
            sequence = entry.get("sequence")
            if sequence is None:
                sequence = by_term.get(entry.get("term"))
            if sequence is None:
                errors.append(f"{path.name}: unknown entry {entry.get('term')!r}")
                continue
            sequence = int(sequence)
            if sequence not in order:
                errors.append(f"{path.name}: sequence {sequence} not in selection")
                continue
            expected = source_senses.get(sequence)
            senses = entry.get("senses") or []
            if expected is not None and len(senses) != len(expected):
                errors.append(
                    f"{path.name}: {entry.get('term')} has {len(senses)} senses, expected {len(expected)}"
                )
                continue
            clean = []
            for index, sense in enumerate(senses):
                defs = sense.get("defs") or []
                if not isinstance(defs, list):
                    errors.append(f"{path.name}: {entry.get('term')} sense {index + 1} defs is not a list")
                    continue
                if not 1 <= len(defs) <= MAX_DEFS:
                    errors.append(f"{path.name}: {entry.get('term')} sense {index + 1} has {len(defs)} defs")
                    continue
                if any(not isinstance(line, str) or not line.strip() for line in defs):
                    errors.append(f"{path.name}: {entry.get('term')} sense {index + 1} has an empty def")
                    continue
                if any(len(line) > MAX_DEF_LEN for line in defs):
                    errors.append(f"{path.name}: {entry.get('term')} sense {index + 1} def is too long")
                    continue
                source = expected[index] if expected and index < len(expected) else None
                for key in ("notes", "xrefs", "antonyms", "info"):
                    source_values = (source or {}).get(key) or []
                    values = sense.get(key) or []
                    if not isinstance(values, list):
                        errors.append(f"{path.name}: {entry.get('term')} sense {index + 1} {key} is not a list")
                        continue
                    if len(values) != len(source_values):
                        errors.append(
                            f"{path.name}: {entry.get('term')} sense {index + 1} has {len(values)} {key}, "
                            f"expected {len(source_values)}"
                        )
                    if any(not isinstance(value, str) or not value.strip() for value in values):
                        errors.append(f"{path.name}: {entry.get('term')} sense {index + 1} has an empty {key} entry")
                example_ja = sense.get("example_ja")
                source_examples = (source or {}).get("examples") or []
                paraphrases = sense.get("example_paraphrases")
                if paraphrases is None and sense.get("example_paraphrase"):
                    paraphrases = [sense["example_paraphrase"]]
                if not isinstance(paraphrases, list):
                    errors.append(f"{path.name}: {entry.get('term')} sense {index + 1} has no paraphrases")
                    continue
                expected_examples = len(source_examples) if source_examples else 1
                if len(paraphrases) != expected_examples:
                    errors.append(
                        f"{path.name}: {entry.get('term')} sense {index + 1} has {len(paraphrases)} paraphrases, "
                        f"expected {expected_examples}"
                    )
                if source_examples:
                    if example_ja:
                        errors.append(
                            f"{path.name}: {entry.get('term')} sense {index + 1} must keep the source examples"
                        )
                elif not example_ja:
                    errors.append(f"{path.name}: {entry.get('term')} sense {index + 1} needs a new example")
                if any(not isinstance(line, str) or not line.strip() for line in paraphrases):
                    errors.append(f"{path.name}: {entry.get('term')} sense {index + 1} has an empty paraphrase")
                for field, values in (
                    ("defs", defs),
                    ("notes", sense.get("notes") or []),
                    ("info", sense.get("info") or []),
                    ("xrefs", sense.get("xrefs") or []),
                    ("antonyms", sense.get("antonyms") or []),
                    ("example_ja", [example_ja] if example_ja else []),
                    ("example_paraphrases", paraphrases),
                ):
                    for value in values:
                        if isinstance(value, str) and LATIN_RE.search(value):
                            errors.append(
                                f"{path.name}: {entry.get('term')} sense {index + 1} has English in {field}: {value[:50]!r}"
                            )
                if len(set(defs)) != len(defs):
                    errors.append(f"{path.name}: {entry.get('term')} sense {index + 1} repeats a definition")
                clean.append(
                    {
                        "defs": [line.strip() for line in defs],
                        "notes": [line.strip() for line in (sense.get("notes") or [])],
                        "example_ja": (example_ja or None),
                        "example_paraphrases": [line.strip() for line in paraphrases],
                        "info": [line.strip() for line in (sense.get("info") or [])],
                        "xrefs": [line.strip() for line in (sense.get("xrefs") or [])],
                        "antonyms": [line.strip() for line in (sense.get("antonyms") or [])],
                    }
                )
            if len(clean) != len(senses):
                continue
            if sequence in merged:
                print(f"WARN {path.name}: duplicate entry for sequence {sequence}; keeping the first")
                continue
            merged[sequence] = {
                "sequence": sequence,
                "term": entry.get("term") or selection["entries"][order[sequence]]["term"],
                "senses": clean,
            }

    if errors:
        for error in errors[:40]:
            print("ERROR", error)
        if len(errors) > 40:
            print(f"... and {len(errors) - 40} more errors")
        raise SystemExit(f"{len(errors)} merge errors")

    entries = [merged[sequence] for sequence in sorted(merged, key=lambda seq: order[seq])]
    definitions = {
        "created": dt.date.today().isoformat(),
        "source": selection.get("source"),
        "entries": entries,
    }
    write_json(DEFINITIONS, definitions)
    missing = len(selection["entries"]) - len(entries)
    print(f"merged {len(entries)} definitions ({missing} selected sequences still missing)")
    return definitions


def main() -> None:
    merge()


if __name__ == "__main__":
    main()
