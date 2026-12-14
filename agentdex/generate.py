"""Generate Japanese definitions through an OpenAI-compatible chat API."""

from __future__ import annotations

import json
import os
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from .paths import BATCHES, GENERATED
from .util import read_json, write_json

SYSTEM = """You write Japanese definitions for AgentDex, a monolingual learner's dictionary.
Your reader studies Japanese at JLPT N4-N2 level.

Rules:
- Plain form (だ・である). Short sentences, at most 40 Japanese characters per line, at most 3 lines per sense.
- Never use the headword, its reading, or an inflected form inside its own definition. No circular definitions.
- Cover every source sense, in the same order. Never add, merge, or drop a sense.
- Prefer JLPT N5-N3 vocabulary and common kanji. Avoid rare synonyms, archaisms, and jargon.
- Every sense needs "example_paraphrases": a list of simple Japanese rewordings, one per source example, each at most 60 characters.
- If the source sense has examples, set "example_ja" to null and keep the source sentences unchanged.
- If the source sense has no example, write a new 8-20 character example in "example_ja" and one paraphrasing line.
- Translate each "notes", "info", "xrefs", and "antonyms" entry into short Japanese; keep the same count and order.
- Translate source notes and xref/antonym glosses into short Japanese; use empty lists when there is none.
- No English words (except established acronyms). No copied dictionary text. No markdown, HTML, or emoji.
- Return ONLY a JSON object, no prose, no code fences.

Output shape:
{"entries":[{"sequence":1514320,"term":"歩く","senses":[{"defs":["足を交互に動かして、地面を進む。"],"notes":[],"example_ja":null,"example_paraphrases":["歩いて行きますか。それともバスで行きますか。"],"info":[],"xrefs":[],"antonyms":[]}]}]}
"""


def _post(base: str, key: str, model: str, payload: dict, timeout: int = 300) -> dict:
    request = urllib.request.Request(
        base.rstrip("/") + "/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {key}",
            "User-Agent": "AgentDex/0.1",
        },
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.load(response)


def _parse(content: str) -> dict:
    content = content.strip()
    if content.startswith("```"):
        content = content.split("```", 2)[1]
        if content.startswith("json"):
            content = content[4:]
    start = content.find("{")
    end = content.rfind("}")
    if start < 0 or end <= start:
        raise ValueError(f"no JSON object in response: {content[:200]!r}")
    return json.loads(content[start : end + 1])


def _generate_batch(path: Path, base: str, key: str, model: str, temperature: float, overwrite: bool) -> int:
    payload_in = read_json(path)
    entries = payload_in["entries"]
    done: dict[int, dict] = {}
    out_path = GENERATED / path.name
    if out_path.exists() and not overwrite:
        try:
            for entry in read_json(out_path).get("entries", []):
                done[int(entry["sequence"])] = entry
        except Exception:  # noqa: BLE001 - a broken partial file is regenerated
            done = {}
    pending = [entry for entry in entries if int(entry["sequence"]) not in done]
    if not pending:
        print(f"{path.name}: already complete ({len(done)} entries)")
        return 0

    user = (
        "Write AgentDex entries for this batch. Keep the same sense count and order.\n"
        + json.dumps({"entries": pending}, ensure_ascii=False, separators=(",", ":"))
    )
    body = {
        "model": model,
        "temperature": temperature,
        "messages": [
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": user},
        ],
    }
    last: Exception | None = None
    for attempt in range(3):
        try:
            response = _post(base, key, model, body)
            content = response["choices"][0]["message"]["content"]
            generated = _parse(content).get("entries", [])
            by_sequence = {int(entry["sequence"]): entry for entry in generated}
            missing = [int(entry["sequence"]) for entry in pending if int(entry["sequence"]) not in by_sequence]
            if missing:
                raise ValueError(f"response missing {len(missing)} sequences: {missing[:5]}")
            done.update(by_sequence)
            ordered = [done[int(entry["sequence"])] for entry in entries if int(entry["sequence"]) in done]
            write_json(out_path, {"batch": payload_in.get("batch"), "entries": ordered})
            print(f"{path.name}: generated {len(pending)} entries")
            return len(pending)
        except (urllib.error.URLError, KeyError, ValueError, json.JSONDecodeError) as exc:
            last = exc
            time.sleep(2**attempt)
    raise SystemExit(f"{path.name}: generation failed: {last}")


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description="Generate dictionary entries with an OpenAI-compatible API.")
    parser.add_argument("--base", default=os.environ.get("AGENTDEX_API_BASE", ""))
    parser.add_argument("--key", default=os.environ.get("AGENTDEX_API_KEY", ""))
    parser.add_argument("--model", default=os.environ.get("AGENTDEX_MODEL", ""))
    parser.add_argument("--temperature", type=float, default=float(os.environ.get("AGENTDEX_TEMPERATURE", "0.3")))
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--batch", default="", help="batch name or number, default all")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    if not args.base or not args.key or not args.model:
        raise SystemExit("set AGENTDEX_API_BASE, AGENTDEX_API_KEY and AGENTDEX_MODEL (or pass flags)")

    paths = sorted(BATCHES.glob("batch-*.json"))
    if args.batch:
        needle = args.batch.removeprefix("batch-").removesuffix(".json").zfill(3)
        paths = [path for path in paths if path.stem.endswith(needle)]
    if not paths:
        raise SystemExit(f"no batches in {BATCHES}; run `python -m agentdex.batch`")
    GENERATED.mkdir(parents=True, exist_ok=True)

    total = 0
    with ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        futures = {
            pool.submit(_generate_batch, path, args.base, args.key, args.model, args.temperature, args.overwrite): path
            for path in paths
        }
        for future in as_completed(futures):
            try:
                total += future.result()
            except SystemExit as exc:
                print(exc, file=sys.stderr)
    print(f"generated {total} entries")


if __name__ == "__main__":
    main()
