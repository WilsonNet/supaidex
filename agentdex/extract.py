"""Extract a compact, translatable model from a Jitendex term row."""

from __future__ import annotations

import re
from typing import Any

from .structured import clean_text, find_first, find_nodes, items, query_of, sc_class, sc_code, sc_content, text

FOOTNOTE_RE = re.compile(r"\s*\[\d+]\s*$")


def glossary_root(glossary: Any) -> Any:
    if isinstance(glossary, list) and glossary:
        first = glossary[0]
        if isinstance(first, dict) and first.get("type") == "structured-content":
            return first.get("content")
    return glossary


def sense_nodes(value: Any) -> list[dict]:
    return find_nodes(value, lambda node: sc_content(node) == "sense")


def group_nodes(value: Any) -> list[dict]:
    return find_nodes(value, lambda node: sc_content(node) == "sense-group")


def _defs(glossary_node: dict | None) -> list[str]:
    if glossary_node is None:
        return []
    lis = find_nodes(glossary_node.get("content"), lambda node: node.get("tag") == "li")
    if lis:
        defs = [clean_text(node) for node in lis]
    else:
        defs = [clean_text(glossary_node)]
    return [value for value in defs if value]


def _box(node: dict) -> str | None:
    return sc_content(node)


def _example(box: dict) -> dict | None:
    a = find_first(box, lambda node: sc_content(node) == "example-sentence-a")
    b = find_first(box, lambda node: sc_content(node) == "example-sentence-b")
    ja = clean_text(a) if a else ""
    en = ""
    if b is not None:
        english = find_first(b, lambda node: node.get("tag") == "span" and node.get("lang") == "en")
        en = clean_text(english) if english else clean_text(b)
        en = FOOTNOTE_RE.sub("", en).strip()
    if not ja and not en:
        return None
    return {"ja": ja, "en": en}


def _note(box: dict) -> str:
    node = find_first(
        box,
        lambda n: sc_content(n) in ("sense-note-content", "extra-content"),
    )
    return clean_text(node) if node else ""


def _info(box: dict) -> str:
    node = find_first(box, lambda n: sc_content(n) in ("info-gloss-content", "extra-content"))
    return clean_text(node) if node else ""


def _reference(box: dict) -> dict | None:
    gloss_node = find_first(
        box,
        lambda n: sc_content(n) in ("xref-glossary", "antonym-glossary"),
    )
    gloss = clean_text(gloss_node) if gloss_node else ""
    link = find_first(box, lambda n: n.get("tag") == "a")
    return {
        "gloss": gloss,
        "query": query_of(link) if link else None,
        "text": clean_text(link) if link else "",
    }


def parse_sense(node: dict) -> dict:
    glossary_node = find_first(node, lambda n: sc_content(n) == "glossary")
    sense: dict[str, Any] = {
        "defs": _defs(glossary_node),
        "notes": [],
        "examples": [],
        "info": [],
        "xrefs": [],
        "antonyms": [],
    }
    boxes = find_nodes(node, lambda n: sc_class(n) == "extra-box")
    for box in boxes:
        kind = _box(box)
        if kind == "example-sentence":
            example = _example(box)
            if example:
                sense["examples"].append(example)
        elif kind == "sense-note":
            note = _note(box)
            if note:
                sense["notes"].append(note)
        elif kind == "info-gloss":
            info = _info(box)
            if info:
                sense["info"].append(info)
        elif kind == "xref":
            reference = _reference(box)
            if reference:
                sense["xrefs"].append(reference)
        elif kind == "antonym":
            reference = _reference(box)
            if reference:
                sense["antonyms"].append(reference)
    if not sense["defs"] and sense["info"]:
        # A few Jitendex senses (counters, detailed explanations) have no glossary
        # node and put the meaning in an info-gloss box instead.
        sense["defs"] = list(sense["info"])
    return sense


def parse_entry(row: list) -> dict:
    """Turn a Jitendex row into a translatable model. Glossary is not kept."""
    glossary = row[5]
    root = glossary_root(glossary)
    groups = []
    for group in group_nodes(root):
        pos = [
            code
            for code in (
                sc_code(node)
                for node in items(group.get("content"))
                if isinstance(node, dict) and sc_class(node) == "tag"
            )
            if code
        ]
        senses = [parse_sense(node) for node in sense_nodes(group)]
        if senses:
            groups.append({"pos": pos, "senses": senses})
    if not groups:
        senses = [parse_sense(node) for node in sense_nodes(root)]
        if senses:
            groups.append({"pos": [], "senses": senses})
    return {
        "sequence": int(row[6]),
        "term": row[0],
        "reading": row[1],
        "def_tags": row[2] or "",
        "rules": row[3] or "",
        "score": int(row[4] or 0),
        "term_tags": row[7] or "",
        "groups": groups,
    }


def flat_senses(model: dict) -> list[dict]:
    result = []
    for group in model["groups"]:
        for sense in group["senses"]:
            result.append({**sense, "pos": group["pos"]})
    return result


def batch_entry(model: dict, variants: list[str]) -> dict:
    """Compact entry sent to a generator."""
    senses = []
    for sense in flat_senses(model):
        item = {
            "pos": sense["pos"],
            "defs": sense["defs"],
            "notes": sense["notes"],
            "examples": sense["examples"],
            "info": sense["info"],
            "xrefs": sense["xrefs"],
            "antonyms": sense["antonyms"],
        }
        senses.append(item)
    return {
        "sequence": model["sequence"],
        "term": model["term"],
        "reading": model["reading"],
        "variants": variants,
        "senses": senses,
    }
