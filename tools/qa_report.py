#!/usr/bin/env python3
"""Report systematic quality risks in the generated AgentDex data.

This is the machine layer of the review handbook. It does not decide semantic quality;
it finds patterns that historically hid bad entries: repeated generic definitions,
register-only lines, quoted circular definitions, new examples that do not use the
headword, paraphrases that merely repeat the source sentence, homograph clusters, and
structural count drift.

Usage:
    python tools/qa_report.py                 # report to stdout
    python tools/qa_report.py --top 15
    python tools/qa_report.py --out data/reviews/qa-report.md
"""

from __future__ import annotations

import argparse
import collections
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
LATIN_RE = re.compile(r"[a-z]{2,}")
ASCII_PUNCT_RE = re.compile(r"[.,]")
REGISTER_LINES = {
    "古い言い方。",
    "昔の言い方。",
    "女性の言い方。",
    "男性の言い方。",
    "方言。",
    "話し言葉。",
    "くだけた言い方。",
    "丁寧な言い方。",
    "文章語。",
    "専門用語。",
    "俗語。",
    "古い言葉。",
    "昔の言葉。",
}
ALLOWED_LATIN = {"AI", "CPU", "DNA", "EU", "ID", "IT", "JR", "OK", "PDF", "QR", "SNS", "TV", "UK", "URL", "US"}


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def source_batches() -> dict[int, dict]:
    result: dict[int, dict] = {}
    for path in sorted((DATA / "batches").glob("batch-*.json")):
        for entry in load_json(path).get("entries", []):
            result[int(entry["sequence"])] = entry
    return result


def norm(text: str) -> str:
    return re.sub(r"[\s。、，．,.!?！？「」『』]", "", text)


def has_headword(text: str, candidates: list[str]) -> bool:
    for candidate in candidates:
        if not candidate:
            continue
        if candidate in text:
            return True
        if len(candidate) >= 2 and candidate[:-1] in text:
            return True
        if len(candidate) >= 3 and candidate[:2] in text:
            return True
    return False


def main() -> None:
    parser = argparse.ArgumentParser(description="Report systematic quality risks in AgentDex data.")
    parser.add_argument("--top", type=int, default=12, help="items shown per section")
    parser.add_argument("--out", default="", help="write the report to this path")
    args = parser.parse_args()

    definitions = load_json(DATA / "definitions.json")
    selection = load_json(DATA / "selection.json")
    batches = source_batches()
    sel_by_seq = {int(entry["sequence"]): entry for entry in selection["entries"]}

    entries = definitions["entries"]
    flags: list[dict] = []
    def_counter: collections.Counter[str] = collections.Counter()
    def_owners: dict[str, set[str]] = collections.defaultdict(set)
    homographs: dict[tuple[str, str], list[dict]] = collections.defaultdict(list)
    bucket_counts: collections.Counter[str] = collections.Counter()
    bucket_flags: collections.Counter[tuple[str, str]] = collections.Counter()
    total_senses = total_defs = total_paras = total_new_examples = 0

    def add(code: str, severity: str, entry: dict, sense_index: int | None, detail: str) -> None:
        flags.append(
            {
                "code": code,
                "severity": severity,
                "term": entry["term"],
                "sequence": int(entry["sequence"]),
                "sense": (sense_index + 1) if sense_index is not None else None,
                "detail": detail,
            }
        )
        bucket = entry_bucket(entry, batches.get(int(entry["sequence"])))
        bucket_flags[(bucket, code)] += 1

    for entry in selection["entries"]:
        homographs[(entry["term"], entry["reading"])].append(entry)

    for entry in entries:
        sequence = int(entry["sequence"])
        source = batches.get(sequence)
        sel = sel_by_seq.get(sequence, {})
        reading = sel.get("reading", "")
        variants = sorted(
            {
                *(row.get("term", "") for row in sel.get("rows", [])),
                *(row.get("reading", "") for row in sel.get("rows", [])),
            }
            - {""}
        )
        bucket = entry_bucket(entry, source)
        bucket_counts[bucket] += 1
        source_senses = (source or {}).get("senses", [])
        if source and len(source_senses) != len(entry["senses"]):
            add("sense_count_drift", "error", entry, None, f"{len(entry['senses'])} vs source {len(source_senses)}")

        seen_defs: dict[str, int] = {}
        seen_paras: set[str] = set()
        for index, sense in enumerate(entry["senses"]):
            total_senses += 1
            defs = sense.get("defs") or []
            total_defs += len(defs)
            paras = sense.get("example_paraphrases") or []
            total_paras += len(paras)
            src_sense = source_senses[index] if index < len(source_senses) else {}

            for line in defs:
                def_counter[line] += 1
                def_owners[line].add(f"{entry['term']}#{sequence}")
                if len(line) > 60:
                    add("long_definition", "error", entry, index, f"len={len(line)}")
                for match in LATIN_RE.findall(line):
                    if match not in ALLOWED_LATIN and not (match.isupper() and len(match) <= 6):
                        add("latin_in_definition", "error", entry, index, match)
                if ASCII_PUNCT_RE.search(line) and not re.search(r"\d[.,]\d", line):
                    add("ascii_punctuation", "low", entry, index, line)
                if line in seen_defs and seen_defs[line] != index:
                    add("same_definition_twice_in_entry", "high", entry, index, line)
                seen_defs[line] = index
                quoted = re.findall(r"「([^」]*)」", line)
                kana_only = len(entry["term"]) <= 3 and all(
                    0x3040 <= ord(ch) <= 0x30FF for ch in entry["term"]
                )
                if quoted and len(entry["term"]) >= 2 and not kana_only and any(
                    (reading and reading in q) or (entry["term"] in q) for q in quoted
                ):
                    add("quoted_headword", "high", entry, index, line)

            if defs and all(line in REGISTER_LINES for line in defs):
                add("register_only_definition", "high", entry, index, " / ".join(defs))

            for key in ("notes", "info", "xrefs", "antonyms"):
                values = sense.get(key) or []
                source_values = src_sense.get(key) or []
                if len(values) != len(source_values):
                    add("count_drift", "error", entry, index, f"{key}: {len(values)} vs {len(source_values)}")
                for value in values:
                    for match in LATIN_RE.findall(value):
                        if match not in ALLOWED_LATIN and not (match.isupper() and len(match) <= 6):
                            add("latin_in_extra", "error", entry, index, f"{key}: {value[:40]}")

            source_examples = src_sense.get("examples") or []
            if source_examples:
                for source_example, para in zip(source_examples, paras, strict=False):
                    src_ja = source_example.get("ja", "")
                    if norm(para) == norm(src_ja) or (len(norm(src_ja)) > 8 and norm(src_ja) in norm(para)):
                        add("paraphrase_is_source_sentence", "high", entry, index, para[:50])
            else:
                example_ja = sense.get("example_ja")
                if example_ja:
                    total_new_examples += 1
                    candidates = [entry["term"], reading, *variants]
                    if not has_headword(example_ja, candidates):
                        add("new_example_missing_headword", "medium", entry, index, example_ja)
                if not example_ja:
                    add("missing_new_example", "error", entry, index, "")

            for para in paras:
                if para in seen_paras:
                    add("duplicate_paraphrase_in_entry", "low", entry, index, para)
                seen_paras.add(para)
                if len(para) > 60:
                    add("long_paraphrase", "medium", entry, index, f"len={len(para)}")
                for match in LATIN_RE.findall(para):
                    if match not in ALLOWED_LATIN and not (match.isupper() and len(match) <= 6):
                        add("latin_in_paraphrase", "error", entry, index, match)

    # Repeated definition lines across different entries.
    repeated = [
        (line, count, len(def_owners[line]))
        for line, count in def_counter.items()
        if len(def_owners[line]) > 1
    ]
    repeated.sort(key=lambda item: (-item[2], -item[1], item[0]))

    # Homograph clusters: same term+reading in different sequences.
    duplicate_headwords = {key: value for key, value in homographs.items() if len(value) > 1}

    by_code = collections.Counter(flag["code"] for flag in flags)
    out: list[str] = []
    out.append("# AgentDex QA report")
    out.append("")
    out.append(f"- entries: {len(entries)}")
    out.append(f"- senses: {total_senses}")
    out.append(f"- definition lines: {total_defs}")
    out.append(f"- paraphrases: {total_paras}")
    out.append(f"- new examples: {total_new_examples}")
    out.append(f"- flags: {len(flags)}")
    out.append("")
    out.append("## Flags by code")
    out.append("")
    out.append("| code | count | severity |")
    out.append("| --- | ---: | --- |")
    severity = {flag["code"]: flag["severity"] for flag in flags}
    for code, count in by_code.most_common():
        out.append(f"| `{code}` | {count} | {severity[code]} |")
    out.append("")
    out.append("## Entries by primary part of speech")
    out.append("")
    out.append("| bucket | entries |")
    out.append("| --- | ---: |")
    for bucket, count in bucket_counts.most_common():
        out.append(f"| {bucket} | {count} |")
    out.append("")
    out.append("## Repeated definitions across entries")
    out.append("")
    out.append("A repeated line is not automatically wrong, but a line shared by many unrelated")
    out.append("entries is usually generic filler. Check its owners before fixing.")
    out.append("")
    out.append("| line | entries | occurrences |")
    out.append("| --- | ---: | ---: |")
    for line, count, owners in repeated[: args.top]:
        out.append(f"| {line} | {owners} | {count} |")
    out.append("")
    out.append("## Homograph clusters (same term and reading, different sequence)")
    out.append("")
    out.append("Legitimate homographs exist, but clusters need a sense-order and register check.")
    out.append("")
    out.append("| term | reading | sequences |")
    out.append("| --- | --- | --- |")
    for (term, reading), items in sorted(
        duplicate_headwords.items(), key=lambda item: (-len(item[1]), item[0][0])
    )[: args.top]:
        seqs = ", ".join(str(item["sequence"]) for item in items)
        out.append(f"| {term} | {reading} | {seqs} |")
    out.append("")
    out.append("## Flag details")
    out.append("")
    grouped: dict[str, list[dict]] = collections.defaultdict(list)
    for flag in flags:
        grouped[flag["code"]].append(flag)
    for code, items in sorted(grouped.items(), key=lambda item: -len(item[1])):
        out.append(f"### `{code}` ({len(items)})")
        out.append("")
        for flag in items[: args.top]:
            sense = f":{flag['sense']}" if flag["sense"] else ""
            out.append(f"- {flag['term']}#{flag['sequence']}{sense} — {flag['detail']}")
        if len(items) > args.top:
            out.append(f"- ... and {len(items) - args.top} more")
        out.append("")
    out.append("## Review bucket × code matrix")
    out.append("")
    codes = [code for code, _ in by_code.most_common()]
    buckets = [bucket for bucket, _ in bucket_counts.most_common()]
    out.append("| bucket | " + " | ".join(codes) + " |")
    out.append("| --- | " + " | ".join("---:" for _ in codes) + " |")
    for bucket in buckets:
        cells = [str(bucket_flags[(bucket, code)] or "") for code in codes]
        out.append(f"| {bucket} | " + " | ".join(cells) + " |")
    out.append("")
    out.append("## How to use this report")
    out.append("")
    out.append("1. Fix `error` and `high` findings by editing the source generated JSON, not")
    out.append("   `definitions.json` or the zip. Find the sequence in `data/generated/*.json`.")
    out.append("2. Re-run `python -m agentdex.merge && python -m agentdex.build && python -m agentdex.validate dist/agentdex.zip`.")
    out.append("3. Use `tools/review_pack.py` to sample entries for semantic review; this report")
    out.append("   cannot judge whether a definition is correct or natural.")
    out.append("4. Record the review in `data/reviews/` and update `docs/qa.md`.")

    text = "\n".join(out) + "\n"
    if args.out:
        path = Path(args.out)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        print(f"wrote {path}")
    else:
        print(text)


def entry_bucket(entry: dict, source: dict | None) -> str:
    codes: list[str] = []
    if source:
        for sense in source.get("senses", []):
            codes.extend(sense.get("pos") or [])
    if not codes:
        return "other"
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


if __name__ == "__main__":
    main()
