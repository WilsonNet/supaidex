#!/usr/bin/env python3
"""Check full-port definitions across all variants and repair failures via the Go REST API.

Only uses opencode-go/deepseek-v4.1-flash (low reasoning) or *-free models.
"""

from __future__ import annotations

import argparse
import collections
import concurrent.futures
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from full_port import (  # noqa: E402
    ALLOWED_LATIN,
    GEN_A,
    GEN_B,
    ensure_bulk_agent,
    extract_json,
    generate_text,
    load_definitions,
    source_sequences,
)
from supaidex.structured import iter_nodes, sc_content  # noqa: E402

LATIN_RE = re.compile(r"[A-Za-z]{2,}")
QUOTE_RE = re.compile(r"「[^」]*」")
BAD = ROOT / "data" / "full" / "repair-bad.json"
REPAIR_MODEL = "opencode-go/deepseek-v4.1-flash"


def variant_terms() -> tuple[dict[int, set[str]], dict[int, list[tuple[str, list[str]]]]]:
    real, _ = source_sequences()
    variants: dict[int, set[str]] = {}
    sources: dict[int, list[tuple[str, list[str]]]] = {}
    for seq, rows in real.items():
        words: set[str] = set()
        for row in rows:
            words.add(row[0])
            if row[1]:
                words.add(row[1])
        variants[seq] = {w for w in words if len(w) >= 2}
    # English source senses from compact batches.
    for directory in (ROOT / "data" / "full" / "batches" / "a", ROOT / "data" / "full" / "batches" / "b"):
        for path in directory.glob("*.json"):
            for entry in json.loads(path.read_text(encoding="utf-8"))["e"]:
                if isinstance(entry, list):
                    seq, _term, _reading, senses = entry
                    sources[int(seq)] = [("/".join(glosses), [seq]) for glosses in senses]
                else:
                    seq = int(entry["s"])
                    sources[seq] = [("/".join(s["e"]), [seq]) for s in entry["senses"]]
    return variants, sources


def check_line(line: str, words: set[str]) -> list[str]:
    errors: list[str] = []
    if not isinstance(line, str) or not line.strip():
        return ["empty line"]
    if len(line) > 60:
        errors.append(f"length {len(line)}")
    if not any(
        0x3040 <= ord(ch) <= 0x30FF or 0x4E00 <= ord(ch) <= 0x9FFF or 0x3400 <= ord(ch) <= 0x4DBF for ch in line
    ):
        errors.append("not Japanese")
    stripped = line.strip()
    for word in LATIN_RE.findall(line):
        if word in ALLOWED_LATIN or (word.isupper() and len(word) <= 6):
            continue
        if "記号は" in stripped and len(word) <= 3:
            continue
        errors.append(f"Latin {word}")
        break
    haystack = QUOTE_RE.sub("", line)
    for value in words:
        if value in haystack:
            errors.append(f"circular {value}")
            break
    return errors


def scan() -> tuple[list[dict], dict[int, set[str]]]:
    definitions = load_definitions()
    variants, _sources = variant_terms()
    bad: list[dict] = []
    for seq, entry in definitions.items():
        words = variants.get(seq, {entry["term"]})
        for index, sense in enumerate(entry["senses"]):
            errors: list[str] = []
            defs = sense.get("defs") or []
            if not 1 <= len(defs) <= 3:
                errors.append(f"{len(defs)} defs")
            for line in defs:
                errors.extend(check_line(line, words))
            for field in ("notes", "info", "xrefs", "antonyms", "example_paraphrases"):
                for value in sense.get(field) or []:
                    for word in LATIN_RE.findall(value):
                        if word in ALLOWED_LATIN or (word.isupper() and len(word) <= 6):
                            continue
                        if "記号は" in value and len(word) <= 3:
                            continue
                        errors.append(f"Latin {word} in {field}")
                        break
            if errors:
                bad.append(
                    {
                        "sequence": int(seq),
                        "term": entry["term"],
                        "sense": index + 1,
                        "defs": defs,
                        "errors": sorted(set(errors)),
                    }
                )
    BAD.parent.mkdir(parents=True, exist_ok=True)
    BAD.write_text(json.dumps(bad, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return bad, variants


def file_map() -> dict[int, Path]:
    result: dict[int, Path] = {}
    for directory in (GEN_A, GEN_B, ROOT / "data" / "generated"):
        for path in directory.glob("*.json"):
            data = json.loads(path.read_text(encoding="utf-8"))
            for entry in data.get("entries", []):
                seq = int(entry["sequence"])
                if seq not in result or directory != ROOT / "data" / "generated":
                    result[seq] = path
    return result


def repair_batch(entries: list[dict], variants: dict[int, set[str]], sources: dict[int, list[tuple[str, list[str]]]]) -> dict[int, list[list[str]]]:
    # Group by sequence to keep the prompt compact.
    grouped: dict[int, dict] = {}
    for item in entries:
        entry = grouped.setdefault(int(item["sequence"]), {"s": int(item["sequence"]), "t": item["term"], "v": sorted(variants.get(item["sequence"], set())), "senses": []})
        entry["senses"].append(
            {
                "i": item["sense"],
                "e": (sources.get(item["sequence"]) or [])[item["sense"] - 1][0]
                if item["sense"] - 1 < len(sources.get(item["sequence"]) or [])
                else "",
                "d": item["defs"],
                "err": "; ".join(item["errors"]),
            }
        )
    prompt_input = {"r": list(grouped.values())}
    prompt = (
        "Rewrite Japanese dictionary definitions that failed automated checks.\n"
        "For each listed sense return 1-3 short Japanese plain-form lines, each <=60 chars, learner-friendly, "
        "no English. NEVER use the headword, its reading, or any listed variant anywhere in the definition, "
        "even inside quotes or compounds. Keep the meaning of the English gloss and current definition.\n"
        "Return ONLY JSON: {\"r\":[{\"s\":sequence,\"senses\":[{\"i\":sense_number,\"d\":[\"Japanese line\",...]}]}]}\n"
        "Input:\n" + json.dumps(prompt_input, ensure_ascii=False, separators=(",", ":"))
    )
    text, _ = generate_text(REPAIR_MODEL, prompt, timeout=600)
    data = extract_json(text)
    fixed: dict[int, list[list[str]]] = {}
    for row in data.get("r", []):
        seq = int(row.get("s"))
        for sense in row.get("senses", []):
            fixed[(seq, int(sense.get("i")))] = sense.get("d") or []
    return fixed  # type: ignore[return-value]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--fix", action="store_true")
    parser.add_argument("--workers", type=int, default=16)
    args = parser.parse_args()
    ensure_bulk_agent()
    bad, variants = scan()
    print(f"bad senses: {len(bad)} across {len({b['sequence'] for b in bad})} sequences")
    counts = collections.Counter(err.split(" ")[0] for item in bad for err in item["errors"])
    print("error kinds:", dict(counts))
    if not args.fix:
        for item in bad[:20]:
            print(item["sequence"], item["term"], item["sense"], item["errors"], item["defs"])
        return
    _variants, sources = variant_terms()
    files = file_map()
    # Attach file paths.
    for item in bad:
        path = files.get(int(item["sequence"]))
        item["path"] = str(path) if path else None
    pending = [item for item in bad if item["path"]]
    grouped: dict[Path, list[dict]] = collections.defaultdict(list)
    for item in pending:
        grouped[Path(item["path"])].append(item)
    work: list[tuple[Path, list[dict]]] = [(path, items) for path, items in grouped.items()]
    print(f"repair work units: {len(work)}")

    def run(unit: tuple[Path, list[dict]]) -> None:
        path, items = unit
        fixed = repair_batch(items, variants, sources)
        data = json.loads(path.read_text(encoding="utf-8"))
        changed = False
        for entry in data.get("entries", []):
            seq = int(entry["sequence"])
            for sense in entry["senses"]:
                pass
            for idx, sense in enumerate(entry["senses"], start=1):
                key = (seq, idx)
                if key in fixed:
                    lines = fixed[key]
                    if isinstance(lines, list) and lines and all(isinstance(x, str) for x in lines):
                        sense["defs"] = lines
                        changed = True
        if changed:
            path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        list(pool.map(run, work))
    bad2, _ = scan()
    print(f"after repair: {len(bad2)} bad senses across {len({b['sequence'] for b in bad2})} sequences")


if __name__ == "__main__":
    main()
