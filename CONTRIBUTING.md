# Contributing

## Ground rules

1. Read [`STYLE_GUIDE.md`](STYLE_GUIDE.md). Definitions that break it are rejected even if
   they are otherwise correct.
2. Never copy text from another dictionary. Write original wording.
3. Keep Jitendex structure: one output sense per source sense, same order, same tags, same
   rules, same sequence, and same count of notes/info/xrefs/antonyms.
4. Run both validations and `pytest` before opening a PR:
   `python -m agentdex.validate dist/agentdex.zip`,
   `python -m agentdex.validate dist/agentdex-full.zip --full`,
   `python tools/full_repair.py`, and `pytest`. Run
   `python tools/validate_yomitan.py` on any zip you changed.
5. Keep the data license CC BY-SA 4.0 and the code license MIT.
6. Only use `opencode-go/deepseek-v4.1-flash` (low reasoning) or `*-free` models for bulk
   generation; never paid non-Flash models. Do not launch Android emulators; test devices
   explicitly and keep `v*` tags for user-requested releases only.
7. After changing behavior, counts, tools, or measured numbers, update the markdown docs
   in the same PR (`AGENTS.md`, `docs/review-handbook.md`, `docs/full-port.md`,
   `docs/qa.md`, README/CHANGELOG as relevant).

## Fixing a definition

**Seed** — small fixes go directly into `data/generated/<batch>.json`:

```json
{"term": "歩く", "senses": [{"defs": ["..."], "...": "..."}]}
```

Then rebuild:

```bash
python -m agentdex.merge
python -m agentdex.build
python -m agentdex.validate dist/agentdex.zip
```

**Full port** — inspect and patch `data/full/definitions.jsonl.gz` with
`tools/full_edit.py` (the committed source of truth; generated full batches are
gitignored). A patch file has `{"updates": [{"sequence": 1514320, "sense": 1, "fields":
{"defs": ["..."], "notes": [], "info": [], "xrefs": [], "antonyms": []}}]}` and `sense`
is 1-based. Then rebuild and verify:

```bash
python tools/full_edit.py --show 1514320
python tools/full_edit.py --patch /tmp/fixes.json
python tools/full_port.py build --date 2026-12-15
python -m agentdex.validate dist/agentdex-full.zip --full
python tools/full_repair.py
python tools/qa_report.py --full --out data/reviews/qa-report-full.md
```

Run `python tools/validate_yomitan.py dist/agentdex-full.zip` after a full rebuild (takes
about 15 minutes). Do not edit `data/definitions.json` by hand (it is regenerated from
`data/generated/`), and do not edit `dist/agentdex.zip` or `dist/agentdex-full.zip` by
hand; they are generated.

## Adding words

Coverage is full for the pinned Jitendex 2026.11.23.0 release (all 437,367 rows). The seed
selection is controlled by `data/selection.json`; the full port covers every real
sequence. To add a Jitendex headword missing from the full port, first check that the
pinned source actually contains it and update the pin with
`python -m agentdex.fetch_source --latest` (coordinate before regenerating). To add a word
Jitendex does not have, open an issue first. AgentDex is a Jitendex port, not a separate
dictionary project.

## Reviewing AI output

Samples of existing work live in `data/reviews/`. For a new review, generate a stratified
pack with `tools/review_pack.py` (add `--full` for the full port), run
`tools/qa_report.py` (`--full` for the full port), and read
[`docs/review-handbook.md`](docs/review-handbook.md) for the rubric, prompt templates,
and current priorities. Reviewers check, in this order:

1. circular definition (headword, reading, or variant inside definition — including inside
   compounds and quoted patterns),
2. missing or merged senses,
3. unnatural Japanese or machine-translation tone,
4. wrong register (archaic/formal/casual/dialect/gender),
5. examples that do not actually use the headword with the defined sense (full-port senses
   without a source example have no example box — that is expected, not a defect),
6. paraphrase faithfulness (no added facts, no copying the source sentence),
7. leftover English or broken xref/antonym links,
8. copied phrasing from another dictionary.

Record findings in `data/reviews/<name>.md`, update `data/reviews/COVERAGE.md`, and add
systematic changes to `docs/qa.md` so prompts, validators, and future agents improve.

## Commit style

Conventional Commits, small and scoped:

```
feat(data): add 120 common verbs
fix(data): remove circular definition for 歩く
feat(tools): validate example keyword usage
docs: explain licensing obligations
```

## Licensing of contributions

By contributing, you agree that dictionary content is licensed CC BY-SA 4.0 and code is
licensed MIT. Do not contribute text you cannot license that way.
