#!/usr/bin/env python3
"""Validate a built AgentDex zip against Yomitan's published JSON schemas.

The schemas are fetched from the Yomitan repository at run time and cached under
data/cache/yomitan-schemas. They are GPL-3.0; they are used as a test oracle and are not
part of the AgentDex dictionary or its MIT code.
"""

from __future__ import annotations

import json
import sys
import urllib.request
import zipfile
from pathlib import Path

from jsonschema import Draft7Validator

try:  # fastjsonschema compiles the recursive structured-content schema; jsonschema is too slow.
    import fastjsonschema
except ImportError:  # pragma: no cover - dev dependency
    fastjsonschema = None

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache" / "yomitan-schemas"
BASE = "https://raw.githubusercontent.com/yomidevs/yomitan/master/ext/data/schemas"
SCHEMAS = {
    "index": "dictionary-index-schema.json",
    "term": "dictionary-term-bank-v3-schema.json",
    "tag": "dictionary-tag-bank-v3-schema.json",
    "term_meta": "dictionary-term-meta-bank-v3-schema.json",
}


def fetch(name: str) -> dict:
    CACHE.mkdir(parents=True, exist_ok=True)
    path = CACHE / name
    if not path.exists():
        request = urllib.request.Request(f"{BASE}/{name}", headers={"User-Agent": "AgentDex/0.1"})
        with urllib.request.urlopen(request) as response:
            path.write_bytes(response.read())
    return json.loads(path.read_text(encoding="utf-8"))


_COMPILED: dict[int, object] = {}


def check(data, schema: dict, label: str) -> int:
    if fastjsonschema is not None:
        try:
            compiled = _COMPILED.get(id(schema))
            if compiled is None:
                compiled = fastjsonschema.compile(schema)
                _COMPILED[id(schema)] = compiled
            compiled(data)
            return 0
        except fastjsonschema.JsonSchemaValueException as error:
            print(f"{label}: {error.path}: {error.message[:400]}")
            return 1
    validator = Draft7Validator(schema)
    errors = list(validator.iter_errors(data))
    for error in errors[:10]:
        print(f"{label}: {'/'.join(map(str, error.path))}: {error.message[:400]}")
    return len(errors)


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description="Validate dist/agentdex.zip with Yomitan's schemas.")
    parser.add_argument("path", nargs="?", default="dist/agentdex.zip")
    args = parser.parse_args()
    path = Path(args.path)
    if not path.exists():
        raise SystemExit(f"missing {path}")

    schemas = {key: fetch(name) for key, name in SCHEMAS.items()}
    total = 0
    with zipfile.ZipFile(path) as zip_file:
        total += check(json.loads(zip_file.read("index.json")), schemas["index"], "index.json")
        for name in zip_file.namelist():
            if name.startswith("term_bank_") and name.endswith(".json"):
                total += check(json.loads(zip_file.read(name)), schemas["term"], name)
            elif name.startswith("tag_bank_") and name.endswith(".json"):
                total += check(json.loads(zip_file.read(name)), schemas["tag"], name)
            elif name.startswith("term_meta_bank_") and name.endswith(".json"):
                total += check(json.loads(zip_file.read(name)), schemas["term_meta"], name)
    print(f"Yomitan schema errors: {total}")
    sys.exit(1 if total else 0)


if __name__ == "__main__":
    main()
