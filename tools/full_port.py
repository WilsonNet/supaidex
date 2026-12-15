#!/usr/bin/env python3
"""Full Jitendex port pipeline: prepare batches, generate with free models, collect, build.

Usage:
    python tools/full_port.py prepare
    python tools/full_port.py generate --workers 8 --models m1,m2
    python tools/full_port.py collect
    python tools/full_port.py build --date 2026-12-14
"""

from __future__ import annotations

import argparse
import concurrent.futures
import copy
import gzip
import json
import os
import re
import subprocess
import sys
import time
import zipfile
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from supaidex.build import (  # noqa: E402
    ATTRIBUTION,
    BANK_SIZE,
    FIXED_DATE,
    TARGET_BANK_BYTES,
    _rules_for,
    _tag_bank,
    _dump,
)
from supaidex.extract import parse_entry  # noqa: E402
from supaidex.paths import DEFINITIONS, SELECTION, SOURCE_ZIP  # noqa: E402
from supaidex.select_words import _is_archaic  # noqa: E402
from supaidex.source import load_lock, open_zip, read_index, read_styles, term_bank_names  # noqa: E402
from supaidex.structured import iter_nodes, sc_content  # noqa: E402
from supaidex.tags_ja import localize_def_tags  # noqa: E402
from supaidex.transform import apply_generated  # noqa: E402
from supaidex.util import read_json, write_json  # noqa: E402

FULL = ROOT / "data" / "full"
BATCH_A = FULL / "batches" / "a"
BATCH_B = FULL / "batches" / "b"
GEN_A = FULL / "generated" / "a"
GEN_B = FULL / "generated" / "b"
FAILED = FULL / "failed"
DEFS_FULL = FULL / "definitions.jsonl.gz"
META = FULL / "meta.json"
DIST = ROOT / "dist"
FULL_ZIP = DIST / "supaidex-full.zip"
MANIFEST_FULL = DIST / "manifest-full.json"

TIER_A_SIZE = 120
TIER_B_SIZE = 60
LATIN_RE = re.compile(r"[a-z]{2,}")
ALLOWED_LATIN = {"AI", "CPU", "DNA", "EU", "ID", "IT", "JR", "OK", "PDF", "QR", "SNS", "TV", "UK", "URL", "US"}
REDIRECT_RE = re.compile(r"^redirected from (.+)$")
JSON_OBJECT_RE = re.compile(r"\{.*\}", re.S)
BULK_DIR = Path("/tmp/supaidex-bulk")
BULK_CONFIG = {
    "$schema": "https://opencode.ai/config.json",
    "agents": {
        "definer": {
            "mode": "primary",
            "system": "You write Japanese dictionary definitions. Return only the requested JSON. No tools, no markdown, no prose.",
            "permissions": [{"action": "*", "resource": "*", "effect": "deny"}],
        }
    },
}


def ensure_bulk_agent() -> None:
    path = BULK_DIR / ".opencode" / "opencode.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(BULK_CONFIG, ensure_ascii=False, indent=2) + "\n"
    if not path.exists() or path.read_text(encoding="utf-8") != text:
        path.write_text(text, encoding="utf-8")


def api_post(path: str, payload: dict, timeout: int = 600) -> dict:
    proc = subprocess.run(
        ["opencode", "api", "post", path, "--data", json.dumps(payload, ensure_ascii=False)],
        capture_output=True,
        text=True,
        timeout=timeout,
        cwd=str(BULK_DIR),
    )
    if proc.returncode != 0:
        raise RuntimeError(f"opencode api rc={proc.returncode}: {proc.stderr[-200:] or proc.stdout[-200:]}")
    return json.loads(proc.stdout)


def make_session(model_ref: str) -> str:
    provider, model = model_ref.split("/", 1)
    if provider != "opencode-go":
        raise ValueError(f"unsupported provider {provider}")
    model_obj: dict = {"id": model, "providerID": provider}
    if model == "deepseek-v4.1-flash":
        model_obj["variant"] = "low"
    payload = {
        "title": "supaidex bulk",
        "agent": "definer",
        "model": model_obj,
        "location": {"directory": str(BULK_DIR)},
    }
    response = api_post("/api/session", payload, timeout=60)
    return response["data"]["id"]


def generate_text(model_ref: str, prompt: str, timeout: int = 600) -> tuple[str, dict]:
    session_id = make_session(model_ref)
    response = api_post(f"/api/session/{session_id}/generate", {"prompt": prompt}, timeout=timeout)
    data = response["data"]
    return data["text"], data.get("tokens", {})


def source_sequences() -> tuple[dict[int, list[list]], set[int]]:
    real: dict[int, list[list]] = defaultdict(list)
    redirect: set[int] = set()
    with open_zip() as z:
        for name in term_bank_names(z):
            for row in json.loads(z.read(name).decode("utf-8")):
                seq = int(row[6])
                if any(sc_content(n) == "sense" for n in iter_nodes(row[5])):
                    real[seq].append(row)
                else:
                    redirect.add(seq)
    return real, redirect


def primary_key(row: list) -> tuple:
    dt = row[2] or ""
    return (
        1 if _is_archaic(row) else 0,
        0 if "priority\u00a0form" in dt else 1,
        -int(row[4] or 0),
        len(row[0]),
        row[0],
    )


def _build_entry(seq: int, row: list) -> tuple[bool, list | dict] | None:
    model = parse_entry(row)
    flat = [sense for group in model["groups"] for sense in group["senses"]]
    if not flat:
        return None
    complex_entry = any(
        sense["examples"] or any(sense[k] for k in ("notes", "info", "xrefs", "antonyms"))
        for sense in flat
    )
    if not complex_entry:
        return False, [seq, model["term"], model["reading"], [sense["defs"] for sense in flat]]
    senses_out = []
    for group in model["groups"]:
        for sense in group["senses"]:
            item = {"p": group["pos"], "e": sense["defs"]}
            if sense["notes"]:
                item["n"] = sense["notes"]
            if sense["examples"]:
                item["x"] = sense["examples"]
            if sense["info"]:
                item["i"] = sense["info"]
            if sense["xrefs"]:
                item["xr"] = [ref["gloss"] for ref in sense["xrefs"]]
            if sense["antonyms"]:
                item["a"] = [ref["gloss"] for ref in sense["antonyms"]]
            senses_out.append(item)
    return True, {"s": seq, "t": model["term"], "r": model["reading"], "senses": senses_out}


def _write_batches(tier_a: list[list], tier_b: list[dict], prefix: str = "") -> tuple[int, int]:
    BATCH_A.mkdir(parents=True, exist_ok=True)
    BATCH_B.mkdir(parents=True, exist_ok=True)
    for old in list(BATCH_A.glob(f"{prefix}*.json")) + list(BATCH_B.glob(f"{prefix}*.json")):
        old.unlink()
    batches_a = [tier_a[i : i + TIER_A_SIZE] for i in range(0, len(tier_a), TIER_A_SIZE)]
    batches_b = [tier_b[i : i + TIER_B_SIZE] for i in range(0, len(tier_b), TIER_B_SIZE)]
    for number, entries in enumerate(batches_a, start=1):
        tag = f"{prefix}a{number:06d}"
        write_json(BATCH_A / f"{prefix}batch-{number:06d}.json", {"b": tag, "e": entries}, compact=True)
    for number, entries in enumerate(batches_b, start=1):
        tag = f"{prefix}b{number:06d}"
        write_json(BATCH_B / f"{prefix}batch-{number:06d}.json", {"b": tag, "e": entries}, compact=True)
    return len(batches_a), len(batches_b)


def prepare_remaining() -> None:
    seed = {int(e["sequence"]) for e in read_json(SELECTION)["entries"]}
    done = seed | load_done_sequences()
    real, redirect = source_sequences()
    best: dict[int, tuple[tuple, list]] = {}
    for seq, rows in real.items():
        if seq in done:
            continue
        best[seq] = (primary_key(rows[0]), rows[0])
        for row in rows[1:]:
            key = primary_key(row)
            if key < best[seq][0]:
                best[seq] = (key, row)
    tier_a: list[list] = []
    tier_b: list[dict] = []
    for seq in sorted(best):
        built = _build_entry(seq, best[seq][1])
        if built is None:
            continue
        is_complex, item = built
        (tier_b if is_complex else tier_a).append(item)  # type: ignore[arg-type]
    # Remove stale pending old tier-A batches (their outputs do not exist) and all tier-B batches.
    for path in BATCH_A.glob("batch-*.json"):
        if not (GEN_A / path.name).exists():
            path.unlink()
    for path in list(BATCH_A.glob("rem-*.json")) + list(BATCH_B.glob("batch-*.json")):
        path.unlink()
    na, nb = _write_batches(tier_a, tier_b, prefix="rem-")
    meta = read_json(META) if META.exists() else {}
    meta.update(
        {
            "remaining_sequences": len(tier_a) + len(tier_b),
            "remaining_tier_a_entries": len(tier_a),
            "remaining_tier_b_entries": len(tier_b),
            "remaining_tier_a_batches": na,
            "remaining_tier_b_batches": nb,
            "tier_a_size": TIER_A_SIZE,
            "tier_b_size": TIER_B_SIZE,
        }
    )
    write_json(META, meta)
    print(json.dumps(meta, ensure_ascii=False, indent=1))


def prepare() -> None:
    for directory in (BATCH_A, BATCH_B, GEN_A, GEN_B, FAILED):
        directory.mkdir(parents=True, exist_ok=True)
    for old in list(BATCH_A.glob("*.json")) + list(BATCH_B.glob("*.json")):
        old.unlink()
    seed = {int(e["sequence"]) for e in read_json(SELECTION)["entries"]}
    real, redirect = source_sequences()
    best: dict[int, tuple[tuple, list]] = {}
    for seq, rows in real.items():
        if seq in seed:
            continue
        best[seq] = (primary_key(rows[0]), rows[0])
        for row in rows[1:]:
            key = primary_key(row)
            if key < best[seq][0]:
                best[seq] = (key, row)

    tier_a: list[list] = []
    tier_b: list[dict] = []
    sense_total = 0
    for seq in sorted(best):
        model = parse_entry(best[seq][1])
        flat = [sense for group in model["groups"] for sense in group["senses"]]
        if not flat:
            continue
        sense_total += len(flat)
        complex_entry = any(
            sense["examples"] or any(sense[k] for k in ("notes", "info", "xrefs", "antonyms"))
            for sense in flat
        )
        if not complex_entry:
            tier_a.append(
                [
                    seq,
                    model["term"],
                    model["reading"],
                    [sense["defs"] for sense in flat],
                ]
            )
        else:
            senses_out = []
            for group in model["groups"]:
                for sense in group["senses"]:
                    item = {"p": group["pos"], "e": sense["defs"]}
                    if sense["notes"]:
                        item["n"] = sense["notes"]
                    if sense["examples"]:
                        item["x"] = sense["examples"]
                    if sense["info"]:
                        item["i"] = sense["info"]
                    if sense["xrefs"]:
                        item["xr"] = [ref["gloss"] for ref in sense["xrefs"]]
                    if sense["antonyms"]:
                        item["a"] = [ref["gloss"] for ref in sense["antonyms"]]
                    senses_out.append(item)
            tier_b.append({"s": seq, "t": model["term"], "r": model["reading"], "senses": senses_out})

    batches_a = [tier_a[i : i + TIER_A_SIZE] for i in range(0, len(tier_a), TIER_A_SIZE)]
    batches_b = [tier_b[i : i + TIER_B_SIZE] for i in range(0, len(tier_b), TIER_B_SIZE)]
    for number, entries in enumerate(batches_a, start=1):
        write_json(BATCH_A / f"batch-{number:06d}.json", {"b": f"a{number:06d}", "e": entries}, compact=True)
    for number, entries in enumerate(batches_b, start=1):
        write_json(BATCH_B / f"batch-{number:06d}.json", {"b": f"b{number:06d}", "e": entries}, compact=True)
    meta = {
        "source": load_lock(),
        "seed_sequences": len(seed),
        "todo_sequences": len(tier_a) + len(tier_b),
        "total_real_sequences": len(real),
        "redirect_sequences": len(redirect),
        "tier_a_entries": len(tier_a),
        "tier_b_entries": len(tier_b),
        "todo_senses": sense_total,
        "tier_a_batches": len(batches_a),
        "tier_b_batches": len(batches_b),
        "tier_a_size": TIER_A_SIZE,
        "tier_b_size": TIER_B_SIZE,
    }
    write_json(META, meta)
    print(json.dumps(meta, ensure_ascii=False, indent=1))


# ---------------------------------------------------------------------------
# Generation


PROMPT_A = """Write short Japanese definitions for a learner's monolingual dictionary (JLPT N4-N2 readers).
Input JSON shape: {"b":"ID","e":[[sequence, term, reading, [[English glosses for sense 1], [English glosses for sense 2], ...]], ...]}
Return ONLY JSON: {"b":"ID","r":[[sequence, [["Japanese definition line", ...], ["... sense 2 ..."]]], ...]}
Keep the same sequence order and the same number of senses per entry.
Each sense: 1-3 Japanese plain-form lines, each <=60 characters, concrete and learner-friendly.
Never use the headword, its reading, or a variant in its own definition. No English, HTML, markdown, or empty strings.
Write original Japanese; do not copy dictionaries.
Input:
"""

PROMPT_B = """Write Japanese definitions and example paraphrases for a learner's monolingual dictionary (JLPT N4-N2 readers).
Input JSON shape: {"b":"ID","e":[{"s":sequence,"t":term,"r":reading,"senses":[{"p":[POS],"e":[English glosses],"n":[English notes],"x":[{"ja":Japanese example,"en":English translation}],"i":[English info],"xr":[English xref glosses],"a":[English antonym glosses]}]}]}
Return ONLY JSON: {"b":"ID","r":[{"s":sequence,"senses":[{"d":["Japanese definition line",...],"p":["Japanese paraphrase per source example"],"n":["Japanese note"],"i":["Japanese info"],"xr":["Japanese xref gloss"],"a":["Japanese antonym gloss"]}]}]}
Keep the same sequence order and the same number of senses. Omit a field when the source has none.
ARRAY COUNTS MUST MATCH EXACTLY: for every input array n, i, xr, a output an array of Japanese strings with exactly the same number of items and order; for every input x example output one p paraphrase in order.
Each d line and p line <=60 characters, plain form, learner-friendly. Never use the headword, reading, or a variant in its own definition d (quotes do not help); paraphrases and xrefs may naturally mention the word.
No English, HTML, markdown, or empty strings. Write original Japanese; do not copy dictionaries.
Input:
"""


def extract_json(text: str) -> dict:
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```[a-zA-Z]*\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    match = JSON_OBJECT_RE.search(text)
    if not match:
        raise ValueError("no JSON object in output")
    return json.loads(match.group(0))


def parse_ndjson(stdout: str) -> tuple[str, dict]:
    texts: list[str] = []
    tokens: dict = {}
    for line in stdout.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if event.get("type") == "text":
            texts.append(event.get("part", {}).get("text", ""))
        elif event.get("type") == "step_finish":
            tokens = event.get("part", {}).get("tokens", {}) or {}
    return "".join(texts), tokens


def japanese_ok(text: str) -> bool:
    return any(
        0x3040 <= ord(ch) <= 0x30FF or 0x4E00 <= ord(ch) <= 0x9FFF or 0x3400 <= ord(ch) <= 0x4DBF
        for ch in text
    )


def check_text(report: list[str], label: str, text: str, term: str, reading: str, check_circular: bool = True) -> None:
    if not isinstance(text, str) or not text.strip():
        report.append(f"{label}: empty text")
        return
    if len(text) > 60:
        report.append(f"{label}: length {len(text)} > 60")
    if not japanese_ok(text):
        report.append(f"{label}: not Japanese: {text[:30]}")
    for word in LATIN_RE.findall(text):
        if word in ALLOWED_LATIN or (word.isupper() and len(word) <= 6):
            continue
        if "記号は" in text and len(word) <= 3:
            continue
        report.append(f"{label}: English {word}")
        break
    if not check_circular:
        return
    kana_only = len(term) <= 3 and all(0x3040 <= ord(ch) <= 0x30FF for ch in term)
    haystack = re.sub(r"「[^」]*」", "", text) if kana_only else text
    for value in (term, reading):
        if len(value) >= 2 and value in haystack:
            report.append(f"{label}: circular {value}")
            break


def normalize_a(data: dict, batch: dict) -> tuple[list[dict], list[str]]:
    report: list[str] = []
    expected = {int(e[0]): e for e in batch["e"]}
    rows = data.get("r")
    if not isinstance(rows, list):
        return [], ["r is not a list"]
    by_seq = {}
    for row in rows:
        if isinstance(row, list) and len(row) == 2:
            by_seq[int(row[0])] = row[1]
    if set(by_seq) != set(expected):
        report.append(f"sequence mismatch: got {len(by_seq)} expected {len(expected)}")
    entries: list[dict] = []
    for seq in [int(e[0]) for e in batch["e"]]:
        item = expected[seq]
        term, reading = item[1], item[2]
        src_defs = item[3]
        got = by_seq.get(seq)
        if len(src_defs) == 1 and isinstance(got, list) and got:
            # Models sometimes return one list per definition line instead of one list per
            # sense for a single-sense entry. Merge them back into one sense.
            flat: list[str] = []
            for piece in got:
                if isinstance(piece, str):
                    flat.append(piece)
                elif isinstance(piece, list):
                    flat.extend(x for x in piece if isinstance(x, str))
            got = [flat]
        elif isinstance(got, list) and len(got) == len(src_defs) and all(isinstance(x, str) for x in got):
            got = [[x] for x in got]
        if not isinstance(got, list) or len(got) != len(src_defs):
            report.append(f"{seq}: sense count mismatch")
            continue
        senses = []
        for index, defs in enumerate(got):
            if not isinstance(defs, list) or not 1 <= len(defs) <= 3:
                report.append(f"{seq}:{index + 1}: bad defs")
                continue
            for line in defs:
                check_text(report, f"{seq}:{index + 1}", line, term, reading)
            senses.append(
                {
                    "defs": defs,
                    "notes": [],
                    "example_ja": None,
                    "example_paraphrases": [],
                    "info": [],
                    "xrefs": [],
                    "antonyms": [],
                }
            )
        if len(senses) == len(src_defs):
            entries.append({"sequence": seq, "term": term, "senses": senses})
    return entries, report


def normalize_b(data: dict, batch: dict) -> tuple[list[dict], list[str]]:
    report: list[str] = []
    expected = {int(e["s"]): e for e in batch["e"]}
    rows = data.get("r")
    if not isinstance(rows, list):
        return [], ["r is not a list"]
    by_seq = {}
    for row in rows:
        if isinstance(row, dict) and "s" in row:
            by_seq[int(row["s"])] = row.get("senses")
    if set(by_seq) != set(expected):
        report.append(f"sequence mismatch: got {len(by_seq)} expected {len(expected)}")
    entries: list[dict] = []
    for item in batch["e"]:
        seq = int(item["s"])
        term, reading = item["t"], item["r"]
        src_senses = item["senses"]
        got = by_seq.get(seq)
        if not isinstance(got, list) or len(got) != len(src_senses):
            report.append(f"{seq}: sense count mismatch")
            continue
        senses = []
        for index, (g, src) in enumerate(zip(got, src_senses, strict=True)):
            defs = g.get("d") or []
            if not isinstance(defs, list) or not 1 <= len(defs) <= 3:
                report.append(f"{seq}:{index + 1}: bad defs")
                defs = []
            for line in defs:
                check_text(report, f"{seq}:{index + 1}:def", line, term, reading)
            expected_paras = len(src.get("x") or [])
            paras = g.get("p") or []
            if isinstance(paras, list) and len(paras) > expected_paras:
                paras = paras[:expected_paras]
            if expected_paras == 0:
                paras = []
            if not isinstance(paras, list) or len(paras) != expected_paras:
                report.append(f"{seq}:{index + 1}: paraphrase count {len(paras) if isinstance(paras, list) else '?'} vs {expected_paras}")
                paras = []
            for line in paras:
                check_text(report, f"{seq}:{index + 1}:para", line, term, reading, check_circular=False)
            out = {
                "defs": defs,
                "notes": g.get("n") or [],
                "example_ja": None,
                "example_paraphrases": paras,
                "info": g.get("i") or [],
                "xrefs": g.get("xr") or [],
                "antonyms": g.get("a") or [],
            }
            for key, source_key in (("notes", "n"), ("info", "i"), ("xrefs", "xr"), ("antonyms", "a")):
                source_values = src.get(source_key) or []
                values = out[key]
                if key in ("xrefs", "antonyms"):
                    if not isinstance(values, list):
                        values = []
                    values = [v for v in values if isinstance(v, str) and v.strip()]
                    if len(values) > len(source_values):
                        values = values[: len(source_values)]
                    while len(values) < len(source_values) and values:
                        values.append(values[-1])
                    out[key] = values
                elif isinstance(values, list) and len(values) > len(source_values):
                    values = values[: len(source_values)]
                    out[key] = values
                if not isinstance(values, list) or len(values) != len(source_values):
                    report.append(f"{seq}:{index + 1}: {key} count {len(values) if isinstance(values, list) else '?'} vs {len(source_values)}")
                    out[key] = [""] * len(source_values)
                for value in out[key]:
                    if not isinstance(value, str) or not value.strip():
                        report.append(f"{seq}:{index + 1}: empty {key}")
                    else:
                        check_text(report, f"{seq}:{index + 1}:{key}", value, term, reading, check_circular=False)
            senses.append(out)
        if len(senses) == len(src_senses):
            entries.append({"sequence": seq, "term": term, "senses": senses})
    return entries, report


def load_done_sequences() -> set[int]:
    done: set[int] = set()
    for tier_dir in (GEN_A, GEN_B):
        for path in tier_dir.glob("*.json"):
            try:
                data = read_json(path)
            except Exception:
                continue
            for entry in data.get("entries", []):
                done.add(int(entry["sequence"]))
    return done


def run_batch(tier: str, path: Path, models: list[str], index: int) -> tuple[str, str, bool, str]:
    batch = read_json(path)
    prompt = (PROMPT_A if tier == "a" else PROMPT_B) + json.dumps(batch, ensure_ascii=False, separators=(",", ":"))
    out_dir = GEN_A if tier == "a" else GEN_B
    out_path = out_dir / path.name
    if out_path.exists():
        return tier, path.name, True, "cached"
    start = time.time()
    last_error = ""
    for attempt in range(3):
        model = models[(index + attempt) % len(models)]
        try:
            token_model = model
            raw_text, tokens = generate_text(token_model, prompt, timeout=600)
            data = extract_json(raw_text)
            if tier == "a":
                entries, report = normalize_a(data, batch)
            else:
                entries, report = normalize_b(data, batch)
            if report:
                FAILED.mkdir(parents=True, exist_ok=True)
                (FAILED / f"{tier}-{path.stem}-{attempt}.txt").write_text(raw_text, encoding="utf-8")
                last_error = "; ".join(report[:5])
                continue
            write_json(out_path, {"b": batch["b"], "entries": entries})
            return tier, path.name, True, f"{len(entries)} entries {round(time.time() - start, 1)}s {model.split('/')[-1]} out={tokens.get('output')}"
        except Exception as exc:  # noqa: BLE001
            last_error = repr(exc)[:200]
    FAILED.mkdir(parents=True, exist_ok=True)
    write_json(FAILED / f"{tier}-{path.stem}.error.json", {"models": models, "error": last_error})
    return tier, path.name, False, last_error


def generate(args: argparse.Namespace) -> None:
    ensure_bulk_agent()
    models = [m.strip() for m in args.models.split(",") if m.strip()]
    if not models:
        raise SystemExit("no models")
    for model in models:
        if model != "opencode-go/deepseek-v4.1-flash" and not model.endswith("-free"):
            raise SystemExit(f"model not allowed (only opencode-go/deepseek-v4.1-flash or *-free): {model}")
    paths: list[tuple[str, Path]] = []
    if args.tier in ("a", "all"):
        candidates = list(BATCH_A.glob("batch-*.json")) + list(BATCH_A.glob("rem-*.json")) + list(BATCH_A.glob("retry-*.json"))
        paths += [("a", p) for p in sorted(candidates)]
    if args.tier in ("b", "all"):
        paths += [("b", p) for p in sorted(BATCH_B.glob("*.json"))]
    if args.start:
        paths = paths[args.start :]
    if args.limit:
        paths = paths[: args.limit]
    done = load_done_sequences()
    # Do not drop rows from cached files; skip only fully generated batches.
    pending = []
    for tier, path in paths:
        out = (GEN_A if tier == "a" else GEN_B) / path.name
        if out.exists():
            continue
        pending.append((tier, path))
    print(f"total batches {len(paths)}, pending {len(pending)}, already sequences {len(done)}", flush=True)

    completed = 0
    failed = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = {}
        for index, (tier, path) in enumerate(pending):
            futures[pool.submit(run_batch, tier, path, models, index)] = (tier, path)
        for future in concurrent.futures.as_completed(futures):
            tier, name, ok, note = future.result()
            if ok:
                completed += 1
                print(f"[{completed}/{len(pending)}] {tier}/{name} OK {note}", flush=True)
            else:
                failed += 1
                print(f"[{completed}/{len(pending)}] {tier}/{name} FAIL {note}", flush=True)
    print(f"finished ok={completed} failed={failed} pending_initial={len(pending)}", flush=True)


# ---------------------------------------------------------------------------
# Collect


def collect() -> None:
    definitions: dict[int, dict] = {}
    seed = read_json(DEFINITIONS)
    for entry in seed["entries"]:
        definitions[int(entry["sequence"])] = entry
    for tier_dir in (GEN_A, GEN_B):
        for path in sorted(tier_dir.glob("*.json")):
            data = read_json(path)
            for entry in data.get("entries", []):
                definitions[int(entry["sequence"])] = entry
    FULL.mkdir(parents=True, exist_ok=True)
    with gzip.open(DEFS_FULL, "wt", encoding="utf-8") as fh:
        for sequence in sorted(definitions):
            fh.write(json.dumps(definitions[sequence], ensure_ascii=False, separators=(",", ":")))
            fh.write("\n")
    print(f"collected {len(definitions)} definitions into {DEFS_FULL} ({DEFS_FULL.stat().st_size} bytes)")


def load_definitions() -> dict[int, dict]:
    definitions = {}
    seed = read_json(DEFINITIONS)
    for entry in seed["entries"]:
        definitions[int(entry["sequence"])] = entry
    if DEFS_FULL.exists():
        with gzip.open(DEFS_FULL, "rt", encoding="utf-8") as fh:
            for line in fh:
                entry = json.loads(line)
                definitions[int(entry["sequence"])] = entry
    return definitions


# ---------------------------------------------------------------------------
# Build


def _localize_strings(value):
    if isinstance(value, str):
        match = REDIRECT_RE.match(value)
        return f"「{match.group(1)}」からの転送" if match else value
    if isinstance(value, list):
        return [_localize_strings(item) for item in value]
    if isinstance(value, dict):
        return {key: _localize_strings(item) for key, item in value.items()}
    return value


def _localize_redirect(glossary) -> list:
    return _localize_strings(copy.deepcopy(glossary))


def _write_text(zf: zipfile.ZipFile, name: str, text: str) -> None:
    info = zipfile.ZipInfo(name, date_time=FIXED_DATE)
    info.compress_type = zipfile.ZIP_DEFLATED
    info.external_attr = 0o644 << 16
    zf.writestr(info, text, compresslevel=9)


def _write_bytes(zf: zipfile.ZipFile, name: str, data: bytes) -> None:
    info = zipfile.ZipInfo(name, date_time=FIXED_DATE)
    info.compress_type = zipfile.ZIP_DEFLATED
    info.external_attr = 0o644 << 16
    zf.writestr(info, data, compresslevel=9)


def build_full(date: str) -> None:
    definitions = load_definitions()
    expected_seq = 211900
    missing = set()
    DIST.mkdir(parents=True, exist_ok=True)
    out = FULL_ZIP
    lock = load_lock()
    with open_zip() as source:
        source_index = read_index(source)
        styles = read_styles(source)
        index = {
            "title": "Supaidex",
            "format": 3,
            "revision": f"{date.replace('-', '.')}.2",
            "sequenced": True,
            "author": "Wilson Neto and Supaidex contributors",
            "url": "https://github.com/WilsonNet/supaidex",
            "description": (
                "Supaidex Full is an AI-generated monolingual Japanese port of Jitendex. "
                "It keeps Jitendex's terms, readings, part-of-speech tags, deinflection rules, "
                "sense structure, form tables, example sentences, links, media, and attribution, "
                "and replaces English definitions with Japanese definitions. Pre-alpha: AI-generated "
                "definitions may be imprecise."
            ),
            "attribution": ATTRIBUTION,
            "sourceLanguage": "ja",
            "targetLanguage": "ja",
        }
        banks: list[list[str]] = []
        current: list[str] = []
        current_size = 0
        row_count = 0
        real_count = 0
        redirect_count = 0

        def flush() -> None:
            nonlocal current, current_size
            if current:
                banks.append(current)
                current = []
                current_size = 0

        def add_row(row: list) -> None:
            nonlocal current_size, row_count
            text = json.dumps(row, ensure_ascii=False, separators=(",", ":"))
            size = len(text.encode("utf-8")) + 1
            if current and (len(current) >= BANK_SIZE or current_size + size > TARGET_BANK_BYTES):
                flush()
            current.append(text)
            current_size += size
            row_count += 1

        for bank_name in term_bank_names(source):
            for row in json.loads(source.read(bank_name).decode("utf-8")):
                seq = int(row[6])
                glossary_nodes = list(iter_nodes(row[5]))
                has_sense = any(sc_content(n) == "sense" for n in glossary_nodes)
                if has_sense:
                    real_count += 1
                    definition = definitions.get(seq)
                    if definition is None:
                        missing.add(seq)
                        continue
                    glossary, def_tags = apply_generated(row, definition)
                    rules = _rules_for(row, parse_entry(row)) if (row[3] or "") else ""
                    out_row = [row[0], row[1], def_tags, rules, int(row[4] or 0), glossary, seq, row[7] or ""]
                else:
                    redirect_count += 1
                    glossary = _localize_redirect(row[5])
                    out_row = [
                        row[0],
                        row[1],
                        localize_def_tags(row[2] or ""),
                        row[3] or "",
                        int(row[4] or 0),
                        glossary,
                        seq,
                        row[7] or "",
                    ]
                add_row(out_row)
        flush()

        with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
            _write_text(zf, "index.json", json.dumps(index, ensure_ascii=False, indent=2) + "\n")
            _write_text(zf, "styles.css", "/* Supaidex: Jitendex styles, CC BY-SA 4.0 */\n" + styles)
            _write_text(zf, "tag_bank_1.json", _dump(_tag_bank()))
            for number, bank in enumerate(banks, start=1):
                _write_text(zf, f"term_bank_{number}.json", "[" + ",".join(bank) + "]\n")
            for info in source.infolist():
                name = info.filename
                if name.endswith("/") or name in ("index.json", "styles.css") or name.startswith(("term_bank_", "tag_bank_", "term_meta_bank_", "kanji_bank_", "kanji_meta_bank_")):
                    continue
                _write_bytes(zf, name, source.read(name))
            for name in ("NOTICE.md", "LICENSE-DATA"):
                _write_text(zf, name, (ROOT / name).read_text(encoding="utf-8"))
            _write_text(zf, "licenses/OFL-1.1.txt", (ROOT / "licenses" / "OFL-1.1.txt").read_text(encoding="utf-8"))
            source_txt = (
                "Supaidex Full dictionary data\n"
                f"Source: Jitendex {source_index.get('title')} ({source_index.get('revision')})\n"
                f"Source URL: {lock.get('url')}\n"
                f"Source SHA-256: {lock.get('sha256')}\n"
                f"Built: {date}\n"
                "License: CC BY-SA 4.0 (see LICENSE-DATA and NOTICE.md)\n"
            )
            _write_text(zf, "SOURCE.txt", source_txt)

    manifest = {
        "title": index["title"],
        "revision": index["revision"],
        "date": date,
        "source": {"title": source_index.get("title"), "revision": source_index.get("revision"), "file": SOURCE_ZIP.name},
        "definitions": len(definitions),
        "rows": row_count,
        "real_rows": real_count,
        "redirect_rows": redirect_count,
        "banks": len(banks),
        "bytes": out.stat().st_size,
        "missing_definition_sequences": len(missing),
    }
    write_json(MANIFEST_FULL, manifest)
    print(json.dumps(manifest, ensure_ascii=False, indent=1))


def salvage() -> None:
    for tier, batch_dir, gen_dir in (("a", BATCH_A, GEN_A), ("b", BATCH_B, GEN_B)):
        paths = sorted(batch_dir.glob("*.json"))
        for path in paths:
            if path.name.startswith("retry-") or (gen_dir / path.name).exists():
                continue
            batch = read_json(path)
            raws = sorted(FAILED.glob(f"{tier}-{path.stem}-*.txt"))
            if not raws:
                print(f"no raw output for {tier}/{path.name}")
                continue
            try:
                data = extract_json(raws[-1].read_text(encoding="utf-8"))
            except Exception as exc:  # noqa: BLE001
                print(f"cannot parse raw {raws[-1]}: {exc}")
                continue
            if tier == "a":
                entries, _report = normalize_a(data, batch)
                good = {int(e["sequence"]) for e in entries}
                bad = [item for item in batch["e"] if int(item[0]) not in good]
            else:
                entries, _report = normalize_b(data, batch)
                good = {int(e["sequence"]) for e in entries}
                bad = [item for item in batch["e"] if int(item["s"]) not in good]
            if entries:
                write_json(gen_dir / path.name, {"b": batch["b"], "entries": entries})
            if bad:
                write_json(batch_dir / f"retry-{path.name}", {"b": batch["b"] + "r", "e": bad}, compact=True)
                print(f"{tier}/{path.name}: kept {len(entries)}, retry {len(bad)}")
            else:
                print(f"{tier}/{path.name}: salvaged all {len(entries)}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Full Jitendex port pipeline.")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("prepare")
    sub.add_parser("prepare-remaining")
    gen = sub.add_parser("generate")
    gen.add_argument("--tier", choices=["a", "b", "all"], default="all")
    gen.add_argument("--workers", type=int, default=8)
    gen.add_argument("--models", default="opencode-go/deepseek-v4.1-flash,opencode-go/muse-ember-1.1-free,opencode-go/subq-savant-1.4-free")
    gen.add_argument("--start", type=int, default=0)
    gen.add_argument("--limit", type=int, default=0)
    sub.add_parser("collect")
    sub.add_parser("salvage")
    build = sub.add_parser("build")
    build.add_argument("--date", default="2026-12-14")
    args = parser.parse_args()
    if args.command == "prepare":
        prepare()
    elif args.command == "prepare-remaining":
        prepare_remaining()
    elif args.command == "generate":
        generate(args)
    elif args.command == "collect":
        collect()
    elif args.command == "salvage":
        salvage()
    elif args.command == "build":
        build_full(args.date)


if __name__ == "__main__":
    main()
