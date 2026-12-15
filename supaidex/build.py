"""Build the Yomitan dictionary zip."""

from __future__ import annotations

import copy
import datetime as dt
import json
import re
import zipfile

from .extract import parse_entry
from .paths import CACHE, DEFINITIONS, DIST, ROOT, SELECTION, SOURCE_ZIP
from .source import collect_rows, load_lock, open_zip, read_index, read_styles
from .transform import apply_generated
from .tags_ja import TAG_BANK_JA
from .util import read_json, write_json

BANK_SIZE = 2_500
MAX_BANK_BYTES = 5 * 1024 * 1024
TARGET_BANK_BYTES = 4_500_000
FIXED_DATE = (2026, 1, 1, 0, 0, 0)
BANK_RE = re.compile(r"^(term|tag|term_meta|kanji|kanji_meta)_bank_\d+\.json$")

# POS tag -> rule tokens that both Yomitan and DSM understand. Yomitan only knows the
# generic verb classes (v1, v5, vk, vs, vz, adj-i); DSM also needs the detailed JMdict tag.
RULE_MAP: dict[str, tuple[str, ...]] = {
    "v5k": ("v5", "v5k"),
    "v5g": ("v5", "v5g"),
    "v5s": ("v5", "v5s"),
    "v5t": ("v5", "v5t"),
    "v5n": ("v5", "v5n"),
    "v5b": ("v5", "v5b"),
    "v5m": ("v5", "v5m"),
    "v5r": ("v5", "v5r"),
    "v5u": ("v5", "v5u"),
    "v5aru": ("v5", "v5aru"),
    "v5k-s": ("v5", "v5k-s"),
    "v5r-i": ("v5", "v5r-i"),
    "v5u-s": ("v5", "v5u-s"),
    "v5": ("v5",),
    "v1": ("v1",),
    "v1-s": ("v1", "v1-s"),
    "vk": ("vk",),
    "vs": ("vs",),
    "vs-i": ("vs", "vs-i"),
    "vs-s": ("vs", "vs-s"),
    "vs-c": ("vs", "vs-c"),
    "vz": ("vz",),
    "v4r": ("v4r",),
    "v4g": ("v4g",),
    "v4k": ("v4k",),
    "v4m": ("v4m",),
    "v4s": ("v4s",),
    "v4t": ("v4t",),
    "adj-i": ("adj-i",),
    "adj-ix": ("adj-i",),
    "adj-na": ("adj-na",),
    "adj-pn": ("adj-pn",),
}

ALLOWED_RULES = {
    "v1",
    "v1-s",
    "v5",
    "v5k",
    "v5g",
    "v5s",
    "v5t",
    "v5n",
    "v5b",
    "v5m",
    "v5r",
    "v5u",
    "v5aru",
    "v5k-s",
    "v5r-i",
    "v5u-s",
    "vk",
    "vs",
    "vs-i",
    "vs-s",
    "vs-c",
    "vz",
    "v4r",
    "v4g",
    "v4k",
    "v4m",
    "v4s",
    "v4t",
    "adj-i",
    "adj-na",
    "adj-pn",
}

ATTRIBUTION = (
    "Dictionary data: CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/). "
    "Supaidex is an unofficial adaptation of Jitendex © Stephen Kraus 2023-2026 "
    "(https://jitendex.org, CC BY-SA 4.0), which includes JMdict data © EDRDG "
    "(https://www.edrdg.org/, CC BY-SA 4.0 and EDRDG conditions), Tatoeba example sentences "
    "(CC BY 2.0 FR, https://tatoeba.org/), and JmdictFurigana (CC BY-SA). Changes: English "
    "definitions replaced with AI-generated Japanese definitions; English example "
    "translations replaced with Japanese paraphrases; term keys, readings, tags, rules, "
    "forms, examples, media, and attribution kept from Jitendex. Bundled graphics and "
    "HanaMinA glyphs keep their per-file licenses; see NOTICE.md in this zip."
)

DESCRIPTION = (
    "Supaidex is an AI-generated monolingual Japanese dictionary: a learner-first port of "
    "Jitendex. It keeps Jitendex's terms, readings, part-of-speech tags, deinflection rules, "
    "sense structure, form tables, example sentences, and attribution, and replaces the "
    "English definitions with simple Japanese written for learners. Example translations "
    "become short Japanese paraphrases. Pre-alpha: AI-generated content may be imprecise."
)


def _selected_rows(selection: dict) -> dict[int, list[list]]:
    cache = CACHE / "selected-source.json"
    if cache.exists():
        data = read_json(cache)
        return {int(key): value for key, value in data.items()}
    return collect_rows({int(entry["sequence"]) for entry in selection["entries"]})


def _rules_for(row: list, model: dict) -> str:
    tokens: list[str] = []
    for group in model.get("groups", []):
        for code in group.get("pos", []):
            for token in RULE_MAP.get(code, ()):
                if token not in tokens:
                    tokens.append(token)
    for token in (row[3] or "").split():
        if token in ALLOWED_RULES and token not in tokens:
            tokens.append(token)
    return " ".join(tokens)


def _banks(rows: list[list]) -> list[list[list]]:
    banks: list[list[list]] = []
    current: list[list] = []
    size = 0
    for row in rows:
        row_size = len(json.dumps(row, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
        if current and (len(current) >= BANK_SIZE or size + row_size > TARGET_BANK_BYTES):
            banks.append(current)
            current = []
            size = 0
        current.append(row)
        size += row_size + 1
    if current:
        banks.append(current)
    return banks


def _tag_bank() -> list[list]:
    return [
        [localized, category, order, notes, score]
        for localized, category, order, notes, score in TAG_BANK_JA.values()
    ]


def build(date: str | None = None) -> dict:
    selection = read_json(SELECTION)
    definitions = read_json(DEFINITIONS)
    definitions_by_sequence = {int(entry["sequence"]): entry for entry in definitions["entries"]}
    source_rows = _selected_rows(selection)

    rows: list[list] = []
    warnings: list[str] = []
    used_sequences = 0
    for entry in selection["entries"]:
        sequence = int(entry["sequence"])
        generated = definitions_by_sequence.get(sequence)
        if generated is None:
            continue
        available = source_rows[sequence]
        primary = next(
            (row for row in available if row[0] == entry["term"] and row[1] == entry["reading"]),
            available[0],
        )
        glossary, primary_tags = apply_generated(primary, generated)
        primary_model = parse_entry(primary)
        used_sequences += 1
        for variant in entry["rows"]:
            row = next(
                (candidate for candidate in available if candidate[0] == variant["term"] and candidate[1] == variant["reading"]),
                None,
            )
            if row is None:
                warnings.append(f"missing source row {variant['term']}")
                continue
            is_primary = row is primary
            rows.append(
                [
                    row[0],
                    row[1],
                    primary_tags if is_primary else _localized(row[2] or ""),
                    _rules_for(row, primary_model if is_primary else parse_entry(row)),
                    int(row[4] or 0),
                    glossary if is_primary else copy.deepcopy(glossary),
                    sequence,
                    row[7] or "",
                ]
            )

    rows.sort(key=lambda row: (row[6], row[0]))
    if not rows:
        raise SystemExit("no rows to build; generate definitions first")

    date = date or dt.date.today().isoformat()
    index = {
        "title": "Supaidex",
        "format": 3,
        "revision": f"{date.replace('-', '.')}.1",
        "sequenced": True,
        "author": "Wilson Neto and Supaidex contributors",
        "url": "https://github.com/WilsonNet/supaidex",
        "description": DESCRIPTION,
        "attribution": ATTRIBUTION,
        "sourceLanguage": "ja",
        "targetLanguage": "ja",
    }

    with open_zip() as zip_file:
        styles = read_styles(zip_file)
        source_index = read_index(zip_file)
        media = []
        for info in zip_file.infolist():
            name = info.filename
            if name.endswith("/") or name in ("index.json", "styles.css") or BANK_RE.match(name):
                continue
            media.append((name, zip_file.read(name)))

    DIST.mkdir(parents=True, exist_ok=True)
    out = DIST / "supaidex.zip"
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zip_file:
        _write(zip_file, "index.json", json.dumps(index, ensure_ascii=False, indent=2) + "\n")
        _write(zip_file, "styles.css", "/* Supaidex: Jitendex styles, CC BY-SA 4.0 */\n" + styles)
        _write(zip_file, "tag_bank_1.json", _dump(_tag_bank()))
        banks = _banks(rows)
        for number, bank in enumerate(banks, start=1):
            _write(zip_file, f"term_bank_{number}.json", _dump(bank))
        for name, data in media:
            _write_bytes(zip_file, name, data)
        for name in ("NOTICE.md", "LICENSE-DATA"):
            _write(zip_file, name, (ROOT / name).read_text(encoding="utf-8"))
        _write(zip_file, "licenses/OFL-1.1.txt", (ROOT / "licenses" / "OFL-1.1.txt").read_text(encoding="utf-8"))
        lock = load_lock()
        source_txt = (
            "Supaidex dictionary data\n"
            f"Source: Jitendex {source_index.get('title')} ({source_index.get('revision')})\n"
            f"Source URL: {lock.get('url')}\n"
            f"Source SHA-256: {lock.get('sha256')}\n"
            f"Built: {date}\n"
            "License: CC BY-SA 4.0 (see LICENSE-DATA and NOTICE.md)\n"
        )
        _write(zip_file, "SOURCE.txt", source_txt)

    manifest = {
        "title": index["title"],
        "revision": index["revision"],
        "date": date,
        "source": {
            "title": source_index.get("title"),
            "revision": source_index.get("revision"),
            "file": SOURCE_ZIP.name,
        },
        "sequences": used_sequences,
        "rows": len(rows),
        "banks": len(banks),
        "bytes": out.stat().st_size,
        "warnings": warnings,
    }
    write_json(DIST / "manifest.json", manifest)
    print(
        f"built {out} ({out.stat().st_size / 1024 / 1024:.1f} MB): "
        f"{used_sequences} words / {len(rows)} rows / {manifest['banks']} term banks"
    )
    if warnings:
        print(f"{len(warnings)} warnings (see dist/manifest.json)")
    return manifest


def _localized(def_tags: str) -> str:
    from .tags_ja import localize_def_tags

    return localize_def_tags(def_tags)


def _dump(value) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")) + "\n"


def _write(zip_file: zipfile.ZipFile, name: str, text: str) -> None:
    info = zipfile.ZipInfo(name, date_time=FIXED_DATE)
    info.compress_type = zipfile.ZIP_DEFLATED
    info.external_attr = 0o644 << 16
    zip_file.writestr(info, text, compresslevel=9)


def _write_bytes(zip_file: zipfile.ZipFile, name: str, data: bytes) -> None:
    info = zipfile.ZipInfo(name, date_time=FIXED_DATE)
    info.compress_type = zipfile.ZIP_DEFLATED
    info.external_attr = 0o644 << 16
    zip_file.writestr(info, data, compresslevel=9)


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description="Build dist/supaidex.zip.")
    parser.add_argument("--date", default=None, help="title date, default today (YYYY-MM-DD)")
    args = parser.parse_args()
    build(args.date)


if __name__ == "__main__":
    main()
