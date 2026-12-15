"""Validate a built AgentDex zip against Yomitan and project rules."""

from __future__ import annotations

import json
import re
import sys
import zipfile
from pathlib import Path

from .build import ALLOWED_RULES, BANK_RE, BANK_SIZE, MAX_BANK_BYTES
from .extract import _defs, glossary_root
from .structured import find_first, find_nodes, iter_nodes, sc_class, sc_content
from .tags_ja import TAG_BANK_JA

ENGLISH_RE = re.compile(r"[A-Za-z]{2,}")
ALLOWED_LATIN = {
    "AI",
    "CPU",
    "DNA",
    "EU",
    "ID",
    "IT",
    "JR",
    "OK",
    "PDF",
    "QR",
    "SNS",
    "TV",
    "UK",
    "URL",
    "US",
}
PARAPHRASE_PREFIX = "言い換え："
MAX_DEF_LEN = 60
MAX_DEFS = 3
TAG_CATEGORIES = {
    "",
    "archaism",
    "character",
    "dictionary",
    "expression",
    "form",
    "frequency",
    "frequent",
    "name",
    "partOfSpeech",
    "popular",
    "search",
    "style",
    "topic",
}
IMAGE_EXTENSIONS = {".apng", ".avif", ".bmp", ".gif", ".ico", ".jpeg", ".jpg", ".png", ".svg", ".tiff", ".webp"}


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def error(self, message: str) -> None:
        self.errors.append(message)

    def warn(self, message: str) -> None:
        self.warnings.append(message)

    def print(self) -> None:
        for warning in self.warnings[:30]:
            print("WARN ", warning)
        if len(self.warnings) > 30:
            print(f"... and {len(self.warnings) - 30} more warnings")
        for error in self.errors[:50]:
            print("ERROR", error)
        if len(self.errors) > 50:
            print(f"... and {len(self.errors) - 50} more errors")
        print(f"{len(self.errors)} errors, {len(self.warnings)} warnings")


def _visible_texts(value, skip: bool = False, prose: bool = False) -> list[str]:
    result: list[str] = []
    if isinstance(value, str):
        if not skip:
            result.append(value)
        return result
    if isinstance(value, list):
        for item in value:
            result.extend(_visible_texts(item, skip, prose))
        return result
    if not isinstance(value, dict):
        return result
    skip = skip or sc_content(value) in (
        "attribution",
        "forms",
        "lang-source",
        "graphic-attribution",
    )
    if prose and sc_content(value) == "example-sentence-a":
        skip = True
    content = value.get("content")
    if isinstance(content, str):
        if not skip:
            result.append(content)
    else:
        result.extend(_visible_texts(content, skip, prose))
    return result


def _senses(glossary) -> list[dict]:
    return find_nodes(glossary_root(glossary), lambda n: sc_content(n) == "sense")


def _example_texts(sense: dict) -> list[str]:
    nodes = find_nodes(sense, lambda n: sc_content(n) == "example-sentence-b")
    return ["".join(_visible_texts(node)) for node in nodes]


def _check_english(report: Report, label: str, glossary) -> None:
    for text in _visible_texts(glossary, prose=True):
        stripped = text.strip()
        if not stripped:
            continue
        for word in ENGLISH_RE.findall(stripped):
            if word in ALLOWED_LATIN:
                continue
            if word.isupper() and len(word) <= 6:
                continue
            if "記号は" in stripped and len(word) <= 3:
                continue
            report.error(f"{label}: leftover Latin text {word!r} in {stripped[:50]!r}")
            return


def _check_circular(report: Report, label: str, defs: list[str], term: str, reading: str, full: bool = False) -> None:
    from .util import is_kana

    allow_quoted = full or (len(term) <= 3 and all(is_kana(ch) for ch in term))
    for value in (term, reading):
        if len(value) < 2:
            continue
        for definition in defs:
            haystack = definition
            if allow_quoted:
                haystack = re.sub(r"「[^」]*」", "", definition)
            if value in haystack:
                report.error(f"{label}: circular definition uses {value!r}: {definition!r}")
                return


def _check_defs(report: Report, label: str, sense: dict) -> list[str]:
    glossary = find_first(sense, lambda n: sc_content(n) == "glossary")
    defs = _defs(glossary)
    if not defs:
        report.error(f"{label}: sense has no definitions")
        return defs
    if len(defs) > MAX_DEFS:
        report.error(f"{label}: sense has {len(defs)} definitions (max {MAX_DEFS})")
    for definition in defs:
        if len(definition) > MAX_DEF_LEN:
            report.error(f"{label}: definition too long ({len(definition)}): {definition!r}")
        if "," in definition or "." in definition:
            report.warn(f"{label}: ASCII punctuation in {definition!r}")
        if not any("\u3040" <= ch <= "\u30ff" or "\u4e00" <= ch <= "\u9fff" for ch in definition):
            report.error(f"{label}: definition is not Japanese: {definition!r}")
    return defs


def _check_nodes(report: Report, label: str, glossary, image_names: set[str]) -> None:
    for node in iter_nodes(glossary):
        tag = node.get("tag")
        data = node.get("data")
        if isinstance(data, dict):
            for key, value in data.items():
                if not isinstance(value, str):
                    report.error(f"{label}: data value for {key!r} is not a string")
        if tag == "img":
            path = node.get("path")
            if not isinstance(path, str) or not path:
                report.error(f"{label}: image without path")
            elif path not in image_names:
                report.error(f"{label}: image path not in zip: {path}")
        if tag == "a":
            href = node.get("href")
            if isinstance(href, str) and not (
                href.startswith("?") or href.startswith("http://") or href.startswith("https://") or href.startswith("#")
            ):
                report.error(f"{label}: bad link href {href!r}")
        title = node.get("title")
        if isinstance(title, str) and re.search(r"[a-z]{3,}", title):
            report.warn(f"{label}: untranslated title {title!r}")


def validate(path: Path, check_source: bool = True, full: bool = False) -> Report:
    report = Report()
    if not path.exists():
        report.error(f"missing {path}")
        return report

    with zipfile.ZipFile(path) as zip_file:
        names = zip_file.namelist()
        if zip_file.testzip() is not None:
            report.error("zip CRC check failed")
        if len(names) != len(set(names)):
            report.error("zip contains duplicate entry names")
        for name in names:
            if name.endswith(".json") and name != "index.json" and not BANK_RE.match(name):
                report.error(f"unexpected JSON file at bank root: {name}")
        image_names = {
            name
            for name in names
            if Path(name).suffix.lower() in IMAGE_EXTENSIONS
        }
        if "index.json" not in names:
            report.error("index.json missing")
            return report
        if "styles.css" not in names:
            report.warn("styles.css missing")
        else:
            css = zip_file.read("styles.css").decode("utf-8", errors="replace")
            if not css.strip():
                report.error("styles.css is empty")
            if "@import" in css:
                report.error("styles.css contains @import")
            if css.count("{") != css.count("}"):
                report.error("styles.css has unbalanced braces")
        index = json.loads(zip_file.read("index.json"))
        for field in ("title", "format", "revision", "sequenced", "sourceLanguage"):
            if field not in index:
                report.error(f"index.json missing {field}")
        if index.get("format") != 3:
            report.error(f"index.json format is {index.get('format')}, expected 3")
        if index.get("sequenced") is not True:
            report.error("index.json sequenced must be true")
        if index.get("sourceLanguage") != "ja":
            report.error("index.json sourceLanguage must be ja")
        if index.get("targetLanguage") != "ja":
            report.error("index.json targetLanguage must be ja")
        revision = str(index.get("revision", ""))
        if not re.fullmatch(r"\d+(?:\.\d+){2,}", revision):
            report.error(f"index.json revision is not numeric: {revision!r}")
        title = index.get("title")
        if not isinstance(title, str) or not title.strip():
            report.error("index.json title is empty")
        elif title != "AgentDex":
            report.warn(f"index.json title is {title!r}, expected 'AgentDex'")
        if index.get("isUpdatable"):
            for field in ("indexUrl", "downloadUrl"):
                url = str(index.get(field, ""))
                if not url.startswith(("http://", "https://")):
                    report.error(f"index.json {field} must be an absolute URL when isUpdatable is true")
        if "tagMeta" in index:
            report.error("index.json tagMeta must be absent")
        if "frequencyMode" in index:
            report.warn("index.json frequencyMode is set without a frequency bank")

        tags: dict[str, list] = {}
        for name in names:
            if name.startswith("tag_bank_") and name.endswith(".json"):
                for row in json.loads(zip_file.read(name)):
                    if not isinstance(row, list) or len(row) != 5:
                        report.error(f"{name}: tag row is not 5 elements")
                        continue
                    tag_name, category, order, notes, score = row
                    if not isinstance(tag_name, str) or not tag_name:
                        report.error(f"{name}: empty tag name")
                        continue
                    if " " in tag_name:
                        report.error(f"{name}: tag name contains an ASCII space: {tag_name!r}")
                    if tag_name in tags:
                        report.error(f"{name}: duplicate tag {tag_name!r}")
                    if category not in TAG_CATEGORIES:
                        report.error(f"{name}: bad tag category {category!r}")
                    if not isinstance(order, int) or not isinstance(score, int):
                        report.error(f"{name}: tag order/score must be integers")
                    if not isinstance(notes, str):
                        report.error(f"{name}: tag notes must be a string")
                    tags[tag_name] = row
        if not tags:
            report.error("no tag banks")
        for expected in (value[0] for value in TAG_BANK_JA.values()):
            if expected not in tags:
                report.warn(f"tag bank missing {expected!r}")

        seen: set[tuple[str, str]] = set()
        keys: set[tuple[str, str, int, str]] = set()
        row_count = 0
        sequence_senses: dict[int, int] = {}
        number_re = re.compile(r"term_bank_(\d+)\.json$")
        term_numbers = sorted(
            int(number_re.search(name).group(1))
            for name in names
            if number_re.search(name)
        )
        if term_numbers != list(range(1, len(term_numbers) + 1)):
            report.error(f"term bank numbers are not contiguous 1..N: {term_numbers}")
        for name in sorted(n for n in names if n.startswith("term_bank_") and n.endswith(".json")):
            info = zip_file.getinfo(name)
            if info.file_size > MAX_BANK_BYTES:
                report.error(f"{name}: bank is {info.file_size} bytes (max {MAX_BANK_BYTES})")
            rows = json.loads(zip_file.read(name))
            if len(rows) > BANK_SIZE:
                report.error(f"{name}: {len(rows)} rows (max {BANK_SIZE})")
            for row in rows:
                row_count += 1
                label = f"{name}:{row_count}"
                if len(row) != 8:
                    report.error(f"{label}: row has {len(row)} fields, expected 8")
                    continue
                term, reading, def_tags, rules, score, glossary, sequence, term_tags = row
                if not term or not isinstance(term, str):
                    report.error(f"{label}: empty term")
                    continue
                if not isinstance(reading, str):
                    report.error(f"{label}: reading is not a string")
                if not isinstance(def_tags, str):
                    report.error(f"{label}: definitionTags is not a string")
                if not isinstance(term_tags, str):
                    report.error(f"{label}: termTags is not a string")
                if not isinstance(score, int):
                    report.error(f"{label}: score is not an integer")
                if not isinstance(sequence, int):
                    report.error(f"{label}: sequence is not an integer")
                key = (term, reading)
                if key in seen:
                    report.warn(f"{label}: same headword/reading in another sequence: {term}/{reading}")
                seen.add(key)
                full_key = (term, reading, int(sequence), def_tags or "")
                if full_key in keys:
                    report.error(f"{label}: duplicate (term, reading, sequence, definitionTags)")
                keys.add(full_key)
                if not isinstance(glossary, list) or not glossary:
                    report.error(f"{label}: glossary is not a list")
                    continue
                if not isinstance(glossary[0], dict) or glossary[0].get("type") != "structured-content":
                    report.error(f"{label}: glossary is not structured-content")
                    continue
                for token in (rules or "").split():
                    if token not in ALLOWED_RULES:
                        report.error(f"{label}: unknown deinflection rule {token!r}")
                for tag in (def_tags or "").split():
                    if tag not in tags:
                        report.error(f"{label}: definition tag {tag!r} not in tag bank")
                for tag in (term_tags or "").split():
                    if tag not in tags:
                        report.error(f"{label}: term tag {tag!r} not in tag bank")
                senses = _senses(glossary)
                if not senses:
                    if full and any(sc_content(n) == "redirect-glossary" for n in iter_nodes(glossary)):
                        _check_english(report, label, glossary)
                        _check_nodes(report, label, glossary, image_names)
                        continue
                    report.error(f"{label}: no senses")
                    continue
                sequence_senses.setdefault(int(sequence), len(senses))
                if sequence_senses[int(sequence)] != len(senses):
                    report.error(f"{label}: sequences share different sense counts")
                _check_english(report, label, glossary)
                _check_nodes(report, label, glossary, image_names)
                for sense in senses:
                    defs = _check_defs(report, label, sense)
                    _check_circular(report, label, defs, term, reading, full=full)
                    example_a = find_first(sense, lambda n: sc_content(n) == "example-sentence-a")
                    example_b = find_first(sense, lambda n: sc_content(n) == "example-sentence-b")
                    if example_a is None and example_b is None:
                        if full:
                            continue
                        report.error(f"{label}: sense has no example")
                        continue
                    if example_a is None or example_b is None:
                        report.error(f"{label}: sense has a partial example")
                        continue
                    paraphrases = _example_texts(sense)
                    if not paraphrases:
                        report.error(f"{label}: sense has no paraphrase")
                    for paraphrase in paraphrases:
                        if not paraphrase.startswith(PARAPHRASE_PREFIX):
                            report.error(f"{label}: example paraphrase missing prefix: {paraphrase[:40]!r}")
                        if len(paraphrase) > MAX_DEF_LEN + len(PARAPHRASE_PREFIX) + 10:
                            report.warn(f"{label}: paraphrase is long ({len(paraphrase)})")
                    if not "".join(_visible_texts(example_a)).strip():
                        report.error(f"{label}: example sentence is empty")

    if check_source and not full:
        _check_against_source(report, sequence_senses)
    print(f"checked {row_count} rows in {path}")
    return report


def _check_against_source(report: Report, sequence_senses: dict[int, int]) -> None:
    from .paths import DEFINITIONS, SELECTION

    if not DEFINITIONS.exists() or not SELECTION.exists():
        report.warn("definitions/selection missing; skipped sense-count cross-check")
        return
    definitions = json.loads(DEFINITIONS.read_text(encoding="utf-8"))
    generated = {int(entry["sequence"]): len(entry["senses"]) for entry in definitions["entries"]}
    selection = json.loads(SELECTION.read_text(encoding="utf-8"))
    for entry in selection["entries"]:
        sequence = int(entry["sequence"])
        if sequence not in generated:
            continue
        if sequence_senses.get(sequence) != generated[sequence]:
            report.error(
                f"sequence {sequence}: built {sequence_senses.get(sequence)} senses, generated {generated[sequence]}"
            )


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description="Validate dist/agentdex.zip.")
    parser.add_argument("path", nargs="?", default="dist/agentdex.zip")
    parser.add_argument("--no-source", action="store_true", help="skip the source sense-count cross-check")
    parser.add_argument("--full", action="store_true", help="allow redirect rows and senses without source examples")
    args = parser.parse_args()
    report = validate(Path(args.path), check_source=not args.no_source, full=args.full)
    report.print()
    sys.exit(1 if report.errors else 0)


if __name__ == "__main__":
    main()
