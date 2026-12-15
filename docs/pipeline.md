# Pipeline

AgentDex is built from three inputs:

1. a **pinned Jitendex archive** (headwords, readings, tags, rules, senses, examples, forms),
2. a **frequency ranking** (which common words to cover first),
3. **generated Japanese text** (definitions, notes, paraphrases).

Everything else is deterministic.

```
Jitendex zip ──► select_words ──► data/selection.json
                                      │
                     batch ───────────┤──► data/batches/batch-*.json
                                      │              │
                                      │       LLM / subagents
                                      │              ▼
                                      │      data/generated/batch-*.json
                                      ▼              │
                                   merge ◄───────────┘
                                      │
                                      ▼
                             data/definitions.json
                                      │
              Jitendex zip ──► build ◄┘
                                      │
                                      ▼
                              dist/agentdex.zip
                                      │
                                  validate
```

## 1. Pin the source

`data/source.lock.json` records the exact release URL, SHA-256, title, and revision.
`python -m agentdex.fetch_source` downloads and verifies it. `--latest` resolves a new
release, shows it, and asks before re-pinning.

Pinning matters: Jitendex updates monthly, and rebuilding from a different release would
silently change headwords, senses, and examples. Note that the `Jitendex/Jitendex` GitHub
repository's own Releases page is stale; the data zips are published under
`stephenmk/stephenmk.github.io` releases (`https://github.com/stephenmk/stephenmk.github.io/releases`).
`agentdex.source.fetch_latest` queries that repository. The current pin is `2026.11.23.0`,
whose release page is from November 2026 despite the old-looking page elsewhere.

## 2. Select the seed vocabulary

`python -m agentdex.select_words --limit 3000`:

- keeps only entries tagged `★` (Jitendex's high-priority marker),
- ranks sequences by `data/frequency.json` (headword or reading match),
- picks one primary row per sequence, preferring non-archaic forms,
- keeps up to three common spelling/reading variants per sequence,
- writes `data/selection.json` and caches the full source rows in
  `data/cache/selected-source.json` (gitignored).

Selection is a ranking, not a judgment: a word outside the seed is not "rare".

## 3. Batch

`python -m agentdex.batch` writes `data/batches/batch-001.json` … and an index. A batch
entry looks like this:

```json
{
  "sequence": 1514320,
  "term": "歩く",
  "reading": "あるく",
  "variants": ["歩く（あるく）"],
  "senses": [
    {
      "pos": ["v5k", "vi"],
      "defs": ["to walk"],
      "note": null,
      "example": {"ja": "歩いて行きますか？それともバスで行きますか？", "en": "Will you go on foot or by bus?"},
      "xref": null,
      "antonym": null
    }
  ]
}
```

Rules for batching:

- batches are packed by input size (24k characters) and entry count (80),
- every source sense is included, in Jitendex order,
- English glosses and translations are included only as source material,
- the English never reaches the built dictionary.

## 4. Generate

### Subagent workflow (used for the seed)

1. One agent receives one batch file, the style guide, and the output path
   `data/generated/<batch>.json`.
2. The agent reads `STYLE_GUIDE.md` and writes exactly the output contract below.
3. A reviewer agent checks a sample of each batch for circular definitions, merged senses,
   machine-translation tone, and leftover English.
4. `python -m agentdex.merge` rejects structural problems before they reach the build.

Batch assignments are recorded in `docs/qa.md`. When generation is resumed, run
`python tools/make_todo.py` to write `data/todo/batch-NNN.json` containing only entries that
do not yet have a generated sequence; agents write `data/generated/todo-batch-NNN.json`.
`merge` reads every `data/generated/*.json`.

### API workflow

```bash
export AGENTDEX_API_BASE=https://api.example.com/v1
export AGENTDEX_API_KEY=...
export AGENTDEX_MODEL=...
python -m agentdex.generate --workers 4
```

`generate` uses the same output contract and resumes partial files. Any OpenAI-compatible
chat endpoint works. The prompt is in `agentdex/generate.py`.

### Output contract

Each generated file is:

```json
{
  "batch": "batch-001",
  "entries": [
    {
      "sequence": 1514320,
      "term": "歩く",
      "senses": [
        {
          "defs": ["足を交互に動かして、地面を進む。"],
          "notes": [],
          "example_ja": null,
          "example_paraphrases": ["歩いて行きますか。それともバスで行きますか。"],
          "info": [],
          "xrefs": [],
          "antonyms": []
        }
      ]
    }
  ]
}
```

- `sequence` must match the batch.
- `senses` must have the same length and order as the source.
- `notes`, `info`, `xrefs`, `antonyms`: one Japanese string per source box, same count.
- `example_ja` is `null` when the source already has examples; otherwise it is a new
  sentence.
- `example_paraphrases`: one line per source example, or exactly one for a new example.

See [`docs/generation-prompt.md`](generation-prompt.md) for the full contract.

## 5. Merge

`python -m agentdex.merge`:

- reads every `data/generated/*.json`,
- checks sense count, definition count and length, example policy, and required fields,
- rejects duplicate or unknown sequences,
- writes `data/definitions.json` in selection order.

Partial generation is allowed: ungenerated sequences are skipped and reported.

## 6. Build

`python -m agentdex.build`:

- re-reads the pinned Jitendex rows for the selected sequences,
- replaces English text nodes in the glossary with generated Japanese,
- localizes part-of-speech and form labels,
- copies forms tables, ruby, cross-reference links, and source attribution verbatim,
- emits one row per selected variant (variants share the sequence's definitions),
- writes Yomitan banks (2,500 rows or 4.5 MB each), `index.json`, localized `tag_bank_1.json`,
  and Jitendex's `styles.css`,
- writes `dist/agentdex.zip` with fixed zip timestamps for reproducible output, plus
  `dist/manifest.json`.

## 7. Validate

`python -m agentdex.validate dist/agentdex.zip` checks:

- Yomitan v3 index fields and bank layout,
- 8-element rows and structured-content glossaries,
- tag names exist in the tag bank,
- every sense has 1–3 Japanese definitions under 60 characters,
- no headword/reading inside its own definition,
- every sense has an example and a `言い換え：` paraphrase,
- no leftover Latin text outside attribution,
- every row has a unique (term, reading),
- built sense counts match the generated definitions,
- vocabulary variants of a sequence share sense counts.

The full port has its own pipeline and validator mode; see
[`docs/full-port.md`](full-port.md):

```
data/source/jitendex-yomitan.zip
        │  tools/full_port.py prepare
        ▼
data/full/batches/{a,b}/*.json ──► generate (Tier A/B) ──► data/full/generated/
        │  collect (normalizes + merges seed)
        ▼
data/full/definitions.jsonl.gz (committed source of truth)
        │  tools/full_port.py build
        ▼
dist/agentdex-full.zip (all 437,367 rows; 176 banks)
        │
python -m agentdex.validate dist/agentdex-full.zip --full
python tools/validate_yomitan.py dist/agentdex-full.zip
python tools/full_repair.py
```

Full mode keeps redirect rows and source-less senses (no invented examples), checks
every real row against its sequence definitions, strips quoted segments in the circular
check (reviewers still catch quoted circularity manually), and allows `記号は` Latin
symbols. Review/edit/rebuild commands are in
[`docs/review-handbook.md`](review-handbook.md).

## 8. Release

1. `pytest`
2. `python -m agentdex.fetch_source`
3. `python -m agentdex.select_words && python -m agentdex.batch` (only when changing
   coverage)
4. `python -m agentdex.merge && python -m agentdex.build && python -m agentdex.validate`
5. Full port: `python tools/full_port.py build --date YYYY-MM-DD`,
   `python -m agentdex.validate dist/agentdex-full.zip --full`,
   `python tools/full_repair.py`, `python tools/validate_yomitan.py dist/agentdex-full.zip`
6. Import the zip into Yomitan and Droid Sentence Miner; look up a noun, a verb, an
   adjective, a particle, and an inflected form.
7. Tag `vX.Y.Z` only when the user explicitly requests a release;
   `.github/workflows/release.yml` attaches the seed zip.

Never tag a test build: Droid Sentence Miner offers every release to every installed app.
Never launch an Android emulator; use a connected physical device and restore its
stay-awake settings afterwards.

## Troubleshooting

- **`missing data/frequency.json`** — provide the ranking described in
  `docs/frequency-source.md`.
- **`source has N senses, generated M`** — the generator merged or dropped senses; fix the
  batch or regenerate it.
- **`definition tag ... not in tag bank`** — a Jitendex priority tag was not localized in
  `agentdex/tags_ja.py`.
- **`leftover Latin text`** — a note, xref, or paraphrase was not translated.
- **Build is slow** — the first `select_words` streams all 437k source rows; later steps
  use `data/cache/selected-source.json`.
