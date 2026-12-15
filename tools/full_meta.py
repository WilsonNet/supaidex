#!/usr/bin/env python3
"""Shared metadata for full-port review tools (POS map from the pinned source)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from agentdex.source import open_zip, term_bank_names  # noqa: E402
from agentdex.structured import iter_nodes, sc_class, sc_code, sc_content  # noqa: E402

CACHE = ROOT / "data" / "cache" / "full-pos-map.json"
POS_CONTENTS = {"part-of-speech-info", "misc-info", "field-info", "dialect-info"}


def full_pos_map() -> dict[int, list[str]]:
    if CACHE.exists():
        return {int(key): value for key, value in json.loads(CACHE.read_text(encoding="utf-8")).items()}
    result: dict[int, list[str]] = {}
    with open_zip() as zip_file:
        for name in term_bank_names(zip_file):
            for row in json.loads(zip_file.read(name).decode("utf-8")):
                seq = int(row[6])
                if seq in result:
                    continue
                codes = [
                    code
                    for code in (
                        sc_code(node)
                        for node in iter_nodes(row[5])
                        if sc_class(node) == "tag" and sc_content(node) in POS_CONTENTS
                    )
                    if code
                ]
                if codes:
                    result[seq] = sorted(set(codes))
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    CACHE.write_text(json.dumps({str(k): v for k, v in result.items()}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return result
