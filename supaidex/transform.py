"""Rebuild a Jitendex glossary with Japanese text while preserving its structure."""

from __future__ import annotations

import copy
import re
from typing import Any

from .extract import glossary_root, sense_nodes
from .structured import find_first, find_nodes, items, sc_class, sc_code, sc_content
from .tags_ja import (
    EXTRA_LABELS,
    LANG_NAMES,
    REFERENCE_LABELS,
    label_for,
    localize_def_tags,
    title_for,
)

EXPLAIN_PREFIX = "言い換え："
FORMS_LABEL = "表記"
FORMS_TITLE = "表記と読みの異形"
LANG_SOURCE_RE = re.compile(r"^(" + "|".join(map(re.escape, LANG_NAMES)) + r"):\s*(.*)$")
OLD_CHARACTER_RE = re.compile(r"^(.+) is the old character form of (.+)$")

TITLE_MAP = {
    "valid form/reading combination": "有効な表記・読みの組み合わせ",
    "high priority form": "優先される表記",
    "rarely used form": "あまり使われない表記",
    "valid only for these forms and/or readings": "これらの表記・読みだけで有効",
    "no associated kanji forms": "対応する漢字表記なし",
    "reading applies to every sense number above": "上のすべての語義に当てはまる読み",
    "archaic or obsolete reading": "古い読み",
    "reading applies only to this sense number": "この語義だけに当てはまる読み",
    "irregular form": "不規則な表記",
    "form applies to every sense number above": "上のすべての語義に当てはまる表記",
    "reading applies only to these sense numbers": "これらの語義だけに当てはまる読み",
    "ateji (phonetic) reading": "当て字の読み",
    "form applies only to this sense number": "この語義だけに当てはまる表記",
    "form applies only to these sense numbers": "これらの語義だけに当てはまる表記",
    "old kanji form (kyūjitai)": "旧字体",
    "jukujikun (idiomatic reading of a kanji compound) or gikun (idiosyncratic reading of a particular kanji)": "熟字訓",
    "Loanwords coined in Japan": "日本で作られた外来語",
}


def localize_title(value: str) -> str:
    if value in TITLE_MAP:
        return TITLE_MAP[value]
    match = OLD_CHARACTER_RE.match(value)
    if match:
        return f"{match.group(1)}は{match.group(2)}の旧字体"
    return value


def _as_list(node: dict) -> list:
    content = node.get("content")
    if isinstance(content, list):
        return content
    if content is None:
        node["content"] = []
        return node["content"]
    node["content"] = [content]
    return node["content"]


def _set_text(node: dict, value: str) -> None:
    node["content"] = value


def _extra_info(sense: dict) -> dict:
    for node in items(sense.get("content")):
        if isinstance(node, dict) and sc_content(node) == "extra-info":
            return node
    extra = {"tag": "div", "data": {"content": "extra-info"}, "content": []}
    _as_list(sense).append(extra)
    return extra


def _add_box(sense: dict, box: dict) -> None:
    extra = _extra_info(sense)
    _as_list(extra).append({"tag": "div", "content": box})


def _example_box(example_ja: str, paraphrase: str) -> dict:
    return {
        "tag": "div",
        "data": {
            "class": "extra-box",
            "content": "example-sentence",
            "source": "supaidex",
            "source-type": "ai",
        },
        "content": [
            {
                "tag": "div",
                "data": {"content": "example-sentence-a"},
                "content": {"tag": "span", "lang": "ja", "content": example_ja},
            },
            {
                "tag": "div",
                "data": {"content": "example-sentence-b"},
                "content": {
                    "tag": "span",
                    "lang": "ja",
                    "content": EXPLAIN_PREFIX + paraphrase,
                },
            },
        ],
    }


def _note_box(note: str) -> dict:
    return {
        "tag": "div",
        "data": {"class": "extra-box", "content": "sense-note"},
        "content": [
            {
                "tag": "div",
                "data": {"class": "extra-label", "content": "sense-note-label"},
                "content": "注",
            },
            {
                "tag": "div",
                "data": {"class": "extra-content", "content": "sense-note-content"},
                "lang": "ja",
                "content": note,
            },
        ],
    }


def _apply_glossary(sense: dict, defs: list[str]) -> None:
    node = find_first(sense, lambda n: sc_content(n) == "glossary")
    if node is None:
        node = {"tag": "ul", "data": {"content": "glossary"}, "content": []}
        _as_list(sense).insert(0, node)
    node["lang"] = "ja"
    node["content"] = [{"tag": "li", "content": line} for line in defs]


def _is_example_box(node: Any) -> bool:
    return (
        isinstance(node, dict)
        and sc_class(node) == "extra-box"
        and sc_content(node) == "example-sentence"
    )


def _strip_example_boxes(value: Any) -> None:
    if isinstance(value, list):
        value[:] = [item for item in value if not _is_example_box(item)]
        for item in value:
            _strip_example_boxes(item)
    elif isinstance(value, dict):
        content = value.get("content")
        if isinstance(content, list):
            value["content"] = [item for item in content if not _is_example_box(item)]
            _strip_example_boxes(value["content"])
        elif isinstance(content, dict):
            if _is_example_box(content):
                value["content"] = []
            else:
                _strip_example_boxes(content)


def _apply_example(sense: dict, generated: dict) -> None:
    boxes = find_nodes(
        sense,
        lambda n: sc_class(n) == "extra-box" and sc_content(n) == "example-sentence",
    )
    paraphrases = generated.get("example_paraphrases") or []
    example_ja = generated.get("example_ja")
    if boxes:
        if len(paraphrases) != len(boxes):
            # Variant rows of one Jitendex sequence can carry a different number of
            # examples than the primary row used for generation. Drop the unmatched
            # example boxes on this row rather than pairing a paraphrase with the wrong
            # sentence. The primary row keeps its examples.
            _strip_example_boxes(sense)
            return
        for box, paraphrase in zip(boxes, paraphrases, strict=True):
            b = find_first(box, lambda n: sc_content(n) == "example-sentence-b")
            if b is not None:
                b["content"] = {
                    "tag": "span",
                    "lang": "ja",
                    "content": EXPLAIN_PREFIX + paraphrase,
                }
        return
    if example_ja and paraphrases:
        _add_box(sense, _example_box(example_ja, paraphrases[0]))


def _apply_info(sense: dict, generated: dict) -> None:
    boxes = find_nodes(
        sense,
        lambda n: sc_class(n) == "extra-box" and sc_content(n) == "info-gloss",
    )
    values = generated.get("info") or []
    if not boxes:
        return
    if len(values) != len(boxes):
        raise ValueError(f"info-gloss count mismatch: {len(boxes)} source, {len(values)} generated")
    for box, value in zip(boxes, values, strict=True):
        node = find_first(box, lambda n: sc_content(n) in ("info-gloss-content", "extra-content"))
        if node is not None:
            node["lang"] = "ja"
            node["content"] = value


def _apply_note(sense: dict, notes: list[str]) -> None:
    boxes = find_nodes(
        sense,
        lambda n: sc_class(n) == "extra-box" and sc_content(n) == "sense-note",
    )
    if boxes:
        if len(notes) != len(boxes):
            raise ValueError(f"note count mismatch: {len(boxes)} source, {len(notes)} generated")
        for box, note in zip(boxes, notes, strict=True):
            content = find_first(
                box,
                lambda n: sc_content(n) in ("sense-note-content", "extra-content"),
            )
            if content is not None:
                content["lang"] = "ja"
                _set_text(content, note)
        return
    for note in notes:
        _add_box(sense, _note_box(note))


def _apply_reference(sense: dict, kind: str, values: list[str]) -> None:
    boxes = find_nodes(
        sense,
        lambda n: sc_class(n) == "extra-box" and sc_content(n) == kind,
    )
    if not boxes:
        return
    if len(values) != len(boxes):
        raise ValueError(f"{kind} count mismatch: {len(boxes)} source, {len(values)} generated")
    for box, value in zip(boxes, values, strict=True):
        gloss = find_first(box, lambda n: sc_content(n) == f"{kind}-glossary")
        if gloss is not None:
            gloss["lang"] = "ja"
            _set_text(gloss, value)


def _replace_strings(value: Any, replacements: list[tuple[str, str]]) -> None:
    if isinstance(value, list):
        for index, item in enumerate(value):
            if isinstance(item, str):
                for pattern, replacement in replacements:
                    item = re.sub(pattern, replacement, item)
                value[index] = item
            else:
                _replace_strings(item, replacements)
        return
    if isinstance(value, dict):
        content = value.get("content")
        if isinstance(content, str):
            for pattern, replacement in replacements:
                content = re.sub(pattern, replacement, content)
            value["content"] = content
        else:
            _replace_strings(content, replacements)


def _localize_lang_source(root: Any) -> None:
    for content in find_nodes(root, lambda n: sc_content(n) == "lang-source-content"):
        lines = items(content.get("content"))
        for index, line in enumerate(lines):
            if not isinstance(line, str):
                continue
            match = LANG_SOURCE_RE.match(line)
            if match:
                lines[index] = f"{LANG_NAMES[match.group(1)]}：{match.group(2)}"
        if isinstance(content.get("content"), str):
            match = LANG_SOURCE_RE.match(content["content"])
            if match:
                content["content"] = f"{LANG_NAMES[match.group(1)]}：{match.group(2)}"
    for node in find_nodes(root, lambda n: sc_content(n) == "lang-source-wasei"):
        node["content"] = "和製"
        node["title"] = "日本で作られた外来語"


def _localize_form_annotations(root: Any) -> None:
    for node in find_nodes(root, lambda n: isinstance(n.get("content"), list)):
        children = node["content"]
        if any(isinstance(child, dict) and sc_class(child) == "form-special" for child in children):
            _replace_strings(children, [(r"\bonly\b", "のみ")])
    for node in find_nodes(
        root,
        lambda n: n.get("tag") == "span"
        and not n.get("data")
        and isinstance(n.get("content"), str)
        and re.search(r"\bonly\b", n["content"]),
    ):
        node["content"] = re.sub(r"\bonly\b", "のみ", node["content"])


def _localize_labels(root: Any) -> None:
    for node in find_nodes(root, lambda n: isinstance(n, dict)):
        if sc_class(node) == "tag" and sc_code(node):
            code = sc_code(node)
            node["content"] = label_for(code)
            node["title"] = title_for(code)
        elif sc_class(node) == "extra-label":
            current = node.get("content")
            if isinstance(current, str) and current in EXTRA_LABELS:
                node["content"] = EXTRA_LABELS[current]
        elif sc_content(node) == "reference-label":
            current = node.get("content")
            if isinstance(current, str) and current in REFERENCE_LABELS:
                node["content"] = REFERENCE_LABELS[current]
        elif sc_content(node) == "forms-label":
            node["content"] = FORMS_LABEL
            node["title"] = FORMS_TITLE
        elif sc_content(node) == "lang-source-label":
            node["content"] = "語源"
        elif isinstance(node.get("title"), str):
            node["title"] = localize_title(node["title"])


def apply_generated(row: list, generated: dict) -> tuple[list, str]:
    """Return (glossary, localized definitionTags) for one Jitendex row."""
    glossary = copy.deepcopy(row[5])
    root = glossary_root(glossary)
    nodes = sense_nodes(root)
    senses = generated.get("senses") or []
    if len(nodes) != len(senses):
        raise ValueError(
            f"{row[0]} / {row[1]}: source has {len(nodes)} senses, generated {len(senses)}"
        )
    for node, sense in zip(nodes, senses, strict=True):
        defs = sense.get("defs") or []
        if not defs:
            raise ValueError(f"{row[0]} / {row[1]}: empty sense")
        _apply_glossary(node, defs)
        _apply_note(node, sense.get("notes") or [])
        _apply_reference(node, "xref", sense.get("xrefs") or [])
        _apply_reference(node, "antonym", sense.get("antonyms") or [])
        _apply_info(node, sense)
        _apply_example(node, sense)
    _localize_labels(root)
    _localize_lang_source(root)
    _localize_form_annotations(root)
    return glossary, localize_def_tags(row[2] or "")
