# AgentDex

**An AI-generated monolingual Japanese dictionary in Yomitan format.**
An unofficial learner-first port of [Jitendex](https://jitendex.org) from Japanese → English to Japanese → Japanese.

> [!WARNING]
> **AgentDex is AI-generated and has not been fully reviewed by native speakers.**
> Definitions may be imprecise, incomplete, unnatural, or simply wrong. Senses can be
> missing or merged incorrectly. Example paraphrases are AI rewrites, not official
> translations. Use AgentDex as a study aid, not as an authority. When a nuance matters,
> check a trusted 国語辞典 (for example 三省堂国語辞典, 新明解国語辞典, or 岩波国語辞典).
> Do not use AgentDex for legal, medical, safety, or contractual decisions.
> Example sentences come from Tatoeba; their sentence IDs and links are preserved, and the
> author and license are shown on the linked Tatoeba page (see [`NOTICE.md`](NOTICE.md)).

AgentDex keeps the shape of Jitendex: the same headwords, readings, part-of-speech tags,
deinflection rules, sense grouping, notes, cross-references, antonyms, variant/forms
tables, example sentences, and source attribution. Only the English text is replaced with
Japanese written for learners.

## Status

Pre-alpha. The repository ships a **seed dictionary of 3,000 common Jitendex sequences**
(3,596 spelling/reading rows, 7,268 senses), including a curated 441-word core of basic
vocabulary and function words. The full pipeline is included so the seed can be extended to
more of Jitendex. Coverage is intentionally partial: a missing word here does not mean the
word does not exist.

The build is pinned to Jitendex **2026.11.23.0** (`data/source.lock.json`) and every bank
is checked against Yomitan's published v3 JSON schemas.

## Full Jitendex port

The full port covers **all 437,367 Jitendex 2026.11.23.0 rows**:

| | count |
| --- | ---: |
| term rows | 437,367 |
| real rows (with senses) | 297,779 |
| redirect rows | 139,588 |
| unique real sequences | 211,900 |
| unique redirect-only sequences | 76,318 |
| senses in real sequences | 357,120 |

It is built by `tools/full_port.py` into **`dist/agentdex-full.zip`** — 37 MB, 176 term
banks, 39,286,185 bytes — using only `opencode-go/deepseek-v4.1-flash` (low reasoning,
Flash 1214) and free models; see [`docs/full-port.md`](docs/full-port.md). The full port
keeps source examples only (senses without a Tatoeba example have no invented example
box). Project validation reports **0 errors** (2,463 warnings, mostly legitimate homograph
and numeric-variant headwords); Yomitan published v3 schemas report **0 errors** as well.

Like the seed, the full port is AI-generated, pre-alpha, and **not semantically reviewed
entry by entry**: definitions are bulk-generated with automated structural/circularity
checks and a repair pass, not the pilot-style human/model review of the seed. Use it as a
broad fallback dictionary, not an authority. Full definitions are committed at
`data/full/definitions.jsonl.gz`; rebuild the zip with
`python tools/full_port.py build --date 2026-12-15` after
`python -m agentdex.fetch_source`.

## What is inside

- **Monolingual definitions** written in simple Japanese (plain form, short sentences).
- **Learner-first wording**: common vocabulary, concrete paraphrases, usage notes, and
  examples for hard basic words such as 歩く, する, は, いい, and counters.
- **Jitendex structure preserved**:
  - sense groups with localized part-of-speech tags (名詞, 五段動詞, 自動詞, …),
  - numbered senses (①②③),
  - sense notes, cross-references, antonyms,
  - spelling/reading tables with Jitendex's priority markers (★, △, ✕, 古, 旧, ▽, ◇),
  - Japanese example sentences with ruby and keyword highlighting,
  - attribution to Jitendex, JMdict, and Tatoeba on every entry that uses them.
- **Yomitan format 3** banks (`term_bank_*.json`, `tag_bank_*.json`, `index.json`,
  `styles.css`) and the original deinflection `rules`, so conjugated lookups work.
- **Reproducible build**: fetch → select → batch → generate → merge → build → validate.

## Install

1. Download `agentdex.zip` from [Releases](https://github.com/WilsonNet/agentdex/releases).
2. **Yomitan** (browser): Settings → Dictionaries → Import dictionary → choose the zip.
3. **Droid Sentence Miner** (Android): Settings → Dictionaries → Import → choose the zip.

The dictionary is monolingual, so set your study language to Japanese and keep a
Japanese→English dictionary installed beside it. AgentDex does not replace Jitendex; it
complements it.

## Build from source

Requires Python 3.11+.

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -e ".[dev]"

python -m agentdex.fetch_source          # download Jitendex into data/source/
python -m agentdex.select_words --limit 3000
python -m agentdex.batch                 # write data/batches/batch-*.json
# fill each batch with data/generated/batch-*.json (LLM, script, or by hand)
python -m agentdex.merge
python -m agentdex.build                 # dist/agentdex.zip
python -m agentdex.validate dist/agentdex.zip
```

Generation can be done by any OpenAI-compatible chat API:

```bash
export AGENTDEX_API_BASE=https://api.example.com/v1
export AGENTDEX_API_KEY=...
export AGENTDEX_MODEL=...
python -m agentdex.generate --workers 4
```

The subagent workflow used to build the seed release is documented in
[`docs/pipeline.md`](docs/pipeline.md). The full Jitendex port is built from committed
`data/full/definitions.jsonl.gz` with `python tools/full_port.py build --date 2026-12-15`
(see [`docs/full-port.md`](docs/full-port.md)).

## Quality rules

Definitions follow [`STYLE_GUIDE.md`](STYLE_GUIDE.md). The most important rules:

- Never define a word with itself (no circular definitions).
- Cover every Jitendex sense; keep sense order.
- Prefer JLPT N5–N3 vocabulary and short sentences.
- Give an example for every sense. Authentic Jitendex/Tatoeba examples are kept; the
  English translation line becomes a simple Japanese paraphrase.
- Never copy text from copyrighted dictionaries. Write original wording.

`python -m agentdex.validate` checks structure, field types, tag validity, circular
definitions, leftover English, sense alignment, and Yomitan import rules.

## Reviewing and improving

AgentDex is pre-alpha and most entries are unreviewed. **New contributors and future
models: read [`AGENTS.md`](AGENTS.md) first, then
[`docs/review-handbook.md`](docs/review-handbook.md).** They contain the artifacts,
source-of-truth rules, review rubric, prompt templates, full-port commands, and open
issues. Both seed and full port have QA and review tooling:

```bash
python tools/qa_report.py --out data/reviews/qa-report-seed.md          # seed risk flags
python tools/qa_report.py --full --out data/reviews/qa-report-full.md   # full port flags
python tools/review_pack.py --count 40 --seed 1 --out data/reviews/pack-01.md
python tools/review_pack.py --full --count 40 --seed 1 --out data/reviews/full-pack-01.md
```

Only 61 seed entries (function words and basic vocabulary) have had semantic review and
fixes. The other 2,939 seed entries and all 208,900 bulk full-port definitions are not
semantically reviewed; track review progress in `data/reviews/COVERAGE.md`. Full
definitions are edited with `tools/full_edit.py` (seed definitions via
`data/generated/*.json`), then rebuilt and validated.

## Licensing

- **Dictionary data**: [CC BY-SA 4.0](LICENSE-DATA). AgentDex's Japanese definitions
  (adaptations of Jitendex's English glosses) and compilation are CC BY-SA 4.0. The
  upstream Jitendex dictionary files are © Stephen Kraus 2023–2026, CC BY-SA 4.0;
  JMdict/EDRDG and Tatoeba material keeps its own notices. AgentDex is a derivative work
  and must stay under CC BY-SA 4.0 or a BY-SA Compatible License.
- **Build code**: [MIT](LICENSE-CODE), except data tables embedded in the build (tag
  labels, localized reference labels), which are CC BY-SA 4.0 like the dictionary data.
  Jitendex's build code is AGPL-3.0-or-later; AgentDex does not copy it.
- **Example sentences**: Tatoeba, CC BY 2.0 FR; per-sentence IDs and links are kept (see
  [`NOTICE.md`](NOTICE.md)).
- **Why not GPL-3.0?** GPLv3 is a software license. CC BY-SA 4.0 is the upstream data
  license and the right fit for a dictionary. CC has designated GPLv3 a BY-SA Compatible
  License (one-way), so a downstream distributor *may* license their contributions under
  GPLv3, but AgentDex does not relicense the data that way. The build tools are MIT. See
  [`docs/licensing.md`](docs/licensing.md).

Attribution requirements are in [`NOTICE.md`](NOTICE.md). If you redistribute AgentDex or
a modified version, keep the attribution and share alike.

## Contributing

Contributions are welcome: better definitions, corrections, new batches, validator rules,
and pipeline improvements. Read [`CONTRIBUTING.md`](CONTRIBUTING.md) and
[`STYLE_GUIDE.md`](STYLE_GUIDE.md) first. Every change to dictionary content must pass:

```bash
python -m agentdex.validate dist/agentdex.zip
pytest
```

## Credits

- [Jitendex](https://github.com/Jitendex/Jitendex) by Stephen Kraus — structure, tags,
  forms, and the original English glosses this port is derived from.
- [JMdict](https://www.edrdg.org/jmdict/j_jmdict.html) by the Electronic Dictionary
  Research and Development Group (EDRDG).
- [Tatoeba](https://tatoeba.org/) — example sentences (CC BY 2.0 FR).
- [JmdictFurigana](https://github.com/Doublevil/JmdictFurigana) — furigana positioning
  (CC BY-SA).
- [Yomitan](https://github.com/yomidevs/yomitan) — dictionary format.
- [Droid Sentence Miner](https://github.com/WilsonNet/droid-sentence-miner) — the
  Android study app this dictionary was built for.

AgentDex is not affiliated with Jitendex, EDRDG, Tatoeba, or Yomitan.
