#!/usr/bin/env python3
"""Write a stratified review pack for a reviewer model.

Picks entries from data/definitions.json across parts of speech so a reviewer does not
only see easy nouns. The pack includes the English source sense, the generated Japanese
definition, the example (source or new), the paraphrase, and notes/xrefs/antonyms.

Usage:
    python tools/review_pack.py --count 40 --seed 1
    python tools/review_pack.py --count 60 --only verbs,function --out data/reviews/pack-01.md
"""

from __future__ import annotations

import argparse
import json
import random
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

BUCKET_QUOTAS = {
    "verbs": 0.28,
    "nouns": 0.22,
    "adjectives": 0.14,
    "function": 0.14,
    "expressions": 0.10,
    "adverbs": 0.07,
    "other": 0.05,
}
BUCKET_JA = {
    "verbs": "動詞",
    "nouns": "名詞",
    "adjectives": "形容詞",
    "function": "助詞・助動詞・接続詞",
    "expressions": "表現・感動詞・ことわざ",
    "adverbs": "副詞",
    "other": "その他",
}


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def bucket_of(entry: dict, source: dict) -> str:
    codes: list[str] = []
    for sense in source.get("senses", []):
        codes.extend(sense.get("pos") or [])
    if any(code.startswith("v") or code in ("vs", "vs-i", "vs-s", "vs-c", "vk", "vz") for code in codes):
        return "verbs"
    if any(code.startswith("adj-") for code in codes):
        return "adjectives"
    if any(code in ("prt", "aux", "aux-v", "aux-adj", "conj") for code in codes):
        return "function"
    if any(code in ("exp", "int", "proverb", "id", "quote") for code in codes):
        return "expressions"
    if any(code in ("adv", "adv-to") for code in codes):
        return "adverbs"
    if any(code in ("n", "n-adv", "n-pr", "n-suf", "n-pref", "n-t", "pn", "num", "ctr") for code in codes):
        return "nouns"
    return "other"


def main() -> None:
    parser = argparse.ArgumentParser(description="Write a stratified review pack.")
    parser.add_argument("--count", type=int, default=40)
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--only", default="", help="comma-separated buckets to include")
    parser.add_argument("--out", default="data/reviews/review-pack.md")
    args = parser.parse_args()

    definitions = load_json(DATA / "definitions.json")
    selection = load_json(DATA / "selection.json")
    sel_by_seq = {int(entry["sequence"]): entry for entry in selection["entries"]}
    source: dict[int, dict] = {}
    for path in sorted((DATA / "batches").glob("batch-*.json")):
        for entry in load_json(path).get("entries", []):
            source[int(entry["sequence"])] = entry

    buckets: dict[str, list[dict]] = defaultdict(list)
    for entry in definitions["entries"]:
        buckets[bucket_of(entry, source.get(int(entry["sequence"]), {}))].append(entry)

    rng = random.Random(args.seed)
    only = {part.strip() for part in args.only.split(",") if part.strip()} or None
    wanted: dict[str, int] = {}
    if only:
        for bucket in only:
            wanted[bucket] = args.count
    else:
        for bucket, ratio in BUCKET_QUOTAS.items():
            wanted[bucket] = max(1, round(args.count * ratio))

    chosen: list[tuple[str, dict]] = []
    for bucket, quota in wanted.items():
        pool = buckets.get(bucket, [])
        if not pool:
            continue
        rng.shuffle(pool)
        for entry in pool[:quota]:
            chosen.append((bucket, entry))

    lines: list[str] = []
    lines.append("# AgentDex review pack")
    lines.append("")
    lines.append(f"Seed {args.seed}, {len(chosen)} entries across {', '.join(BUCKET_JA.get(b, b) for b in wanted)}.")
    lines.append("")
    lines.append("Read `docs/review-handbook.md` first. For every sense check:")
    lines.append("")
    lines.append("1. Is the Japanese definition grammatical, natural, learner-friendly (plain form, <=60 chars)?")
    lines.append("2. Does it cover the English source sense without adding, dropping, or merging senses?")
    lines.append("3. Is it circular (headword/reading/variant inside the definition, even inside a compound or quote)?")
    lines.append("4. Is it too broad, too narrow, or a synonym swap?")
    lines.append("5. Does the example actually illustrate this sense? Does the paraphrase faithfully reword it?")
    lines.append("6. Is the register right (archaic, dialect, casual, polite, female/male speech)?")
    lines.append("7. Are notes/xrefs/antonyms translated and coherent?")
    lines.append("8. Would a JLPT N4-N2 learner understand it without another dictionary?")
    lines.append("")
    lines.append("Report findings as `term#sequence:sense N — severity — problem — suggested fix`.")
    lines.append("")
    current_bucket = None
    for bucket, entry in chosen:
        if bucket != current_bucket:
            lines.append(f"## {BUCKET_JA.get(bucket, bucket)}")
            lines.append("")
            current_bucket = bucket
        sequence = int(entry["sequence"])
        sel = sel_by_seq.get(sequence, {})
        src = source.get(sequence, {})
        lines.append(f"### {entry['term']}（{sel.get('reading', '')}） — sequence {sequence}")
        lines.append("")
        for index, sense in enumerate(entry["senses"]):
            src_sense = (src.get("senses") or [])[index] if index < len(src.get("senses") or []) else {}
            pos = " ".join(src_sense.get("pos") or [])
            lines.append(f"**Sense {index + 1}** — `{pos}`")
            lines.append("")
            lines.append(f"- EN: {'; '.join(src_sense.get('defs') or [])}")
            lines.append(f"- JA: {' / '.join(sense.get('defs') or [])}")
            source_examples = src_sense.get("examples") or []
            if source_examples:
                for i, example in enumerate(source_examples):
                    lines.append(f"- source example {i + 1}: {example.get('ja', '')}")
                lines.append(f"- paraphrase: {' / '.join(sense.get('example_paraphrases') or [])}")
            else:
                lines.append(f"- new example: {sense.get('example_ja') or ''}")
                lines.append(f"- paraphrase: {' / '.join(sense.get('example_paraphrases') or [])}")
            for key, label in (("notes", "notes"), ("info", "info"), ("xrefs", "xrefs"), ("antonyms", "antonyms")):
                values = sense.get(key) or []
                if values:
                    lines.append(f"- {label}: {' / '.join(values)}")
            lines.append("")
        lines.append("")

    path = (ROOT / args.out) if not Path(args.out).is_absolute() else Path(args.out)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {path} ({len(chosen)} entries)")


if __name__ == "__main__":
    main()
