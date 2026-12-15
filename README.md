# Supaidex

**An AI-generated monolingual Japanese dictionary in Yomitan format.**
An unofficial learner-first port of [Jitendex](https://jitendex.org) from Japanese → English to Japanese → Japanese.

> [!WARNING]
> **Supaidex is AI-generated and has not been fully reviewed by native speakers.**
> Definitions may be imprecise, incomplete, unnatural, or simply wrong. Senses can be
> missing or merged incorrectly. Example paraphrases are AI rewrites, not official
> translations. Use Supaidex as a study aid, not as an authority. When a nuance matters,
> check a trusted 国語辞典 (for example 三省堂国語辞典, 新明解国語辞典, or 岩波国語辞典).
> Do not use Supaidex for legal, medical, safety, or contractual decisions.
> Example sentences come from Tatoeba; their sentence IDs and links are preserved, and the
> author and license are shown on the linked Tatoeba page (see [`NOTICE.md`](NOTICE.md)).

Supaidex keeps the shape of Jitendex: the same headwords, readings, part-of-speech tags,
deinflection rules, sense grouping, notes, cross-references, antonyms, variant/forms
tables, example sentences, and source attribution. Only the English text is replaced with
Japanese written for learners.

## Online dictionary

Try it in the browser: **https://wilsonnet.github.io/supaidex/** (GitHub Pages, static,
no account). It searches the complete full port by headword, reading, or romaji, returns
conjugated forms to dictionary form (食べた → 食べる), searches definition text, and keeps
you browsing with 今日の言葉 (word of the day), おまかせ (random word), 拾い読み (daily
picks), a kana-row fore-edge index, and same-reading/kanji exploration from every entry.
The site is Astro + Tailwind, built entirely in CI from the pinned source and committed
full definitions; its sticky header has a **Yomitan download** button for the full port
(`supaidex-full.zip`, 37.5 MB, staged by the same Pages build). Architecture, search
strategy research (SQLite/Turso WASM vs sharded JSON), shard sizes, and validation steps
are in [`docs/site.md`](docs/site.md). For search
engines it ships server-rendered home content plus **2,266 static entry pages**
(`/supaidex/word/<sequence>/`), unique titles/descriptions, canonical URLs, structured
data, Open Graph cards, `robots.txt`, and a 2,267-URL `sitemap.xml`; details and audit in
[`docs/seo.md`](docs/seo.md).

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

It is built by `tools/full_port.py` into **`dist/supaidex-full.zip`** — 37 MB, 176 term
banks, 39,287,863 bytes — using only `opencode-go/deepseek-v4.1-flash` (low reasoning,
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
`python -m supaidex.fetch_source`.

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

1. Download `supaidex-full.zip` from the **Yomitan 用 辞書をダウンロード** button in the
   [online dictionary](https://wilsonnet.github.io/supaidex/) header (direct:
   `https://wilsonnet.github.io/supaidex/supaidex-full.zip`, 37.5 MB).
2. **Yomitan** (browser): Settings → Dictionaries → Import dictionary → choose the zip.
3. **Droid Sentence Miner** (Android): Settings → Dictionaries → Import → choose the zip.

The dictionary is monolingual, so set your study language to Japanese and keep a
Japanese→English dictionary installed beside it. Supaidex does not replace Jitendex; it
complements it.

## Build from source

Requires Python 3.11+.

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -e ".[dev]"

python -m supaidex.fetch_source          # download Jitendex into data/source/
python -m supaidex.select_words --limit 3000
python -m supaidex.batch                 # write data/batches/batch-*.json
# fill each batch with data/generated/batch-*.json (LLM, script, or by hand)
python -m supaidex.merge
python -m supaidex.build                 # dist/supaidex.zip
python -m supaidex.validate dist/supaidex.zip
```

Generation can be done by any OpenAI-compatible chat API:

```bash
export SUPAIDEX_API_BASE=https://api.example.com/v1
export SUPAIDEX_API_KEY=...
export SUPAIDEX_MODEL=...
python -m supaidex.generate --workers 4
```

The subagent workflow used to build the seed release is documented in
[`docs/pipeline.md`](docs/pipeline.md). The full Jitendex port is built from committed
`data/full/definitions.jsonl.gz` with `python tools/full_port.py build --date 2026-12-15`
(see [`docs/full-port.md`](docs/full-port.md)).

### Build the website

Requires Node 24 + pnpm 11.12 and Python 3.11+:

```bash
python -m supaidex.fetch_source
python tools/full_port.py build --date 2026-12-15
python tools/site_data.py                 # site/public/dict/ (gitignored)
python tools/site_fonts.py                # site/public/fonts/ (gitignored)
cd site && pnpm install && pnpm dev       # http://127.0.0.1:4321/supaidex/
pnpm check && pnpm build                  # static output in site/dist
```

`.github/workflows/pages.yml` deploys `site/dist` to GitHub Pages on pushes to `main`
that touch the site, tools, data, or docs. Details in [`docs/site.md`](docs/site.md).

## Quality rules

Definitions follow [`STYLE_GUIDE.md`](STYLE_GUIDE.md). The most important rules:

- Never define a word with itself (no circular definitions).
- Cover every Jitendex sense; keep sense order.
- Prefer JLPT N5–N3 vocabulary and short sentences.
- Give an example for every sense. Authentic Jitendex/Tatoeba examples are kept; the
  English translation line becomes a simple Japanese paraphrase.
- Never copy text from copyrighted dictionaries. Write original wording.

`python -m supaidex.validate` checks structure, field types, tag validity, circular
definitions, leftover English, sense alignment, and Yomitan import rules.

## Reviewing and improving

Supaidex is pre-alpha and most entries are unreviewed. **New contributors and future
models: read [`AGENTS.md`](AGENTS.md) first, then
[`docs/review-handbook.md`](docs/review-handbook.md).** They contain the artifacts,
source-of-truth rules, review rubric, prompt templates, full-port commands, open issues,
and website workflow ([`docs/site.md`](docs/site.md)). Both seed and full port have QA
and review tooling:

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

- **Dictionary data**: [CC BY-SA 4.0](LICENSE-DATA). Supaidex's Japanese definitions
  (adaptations of Jitendex's English glosses) and compilation are CC BY-SA 4.0. The
  upstream Jitendex dictionary files are © Stephen Kraus 2023–2026, CC BY-SA 4.0;
  JMdict/EDRDG and Tatoeba material keeps its own notices. Supaidex is a derivative work
  and must stay under CC BY-SA 4.0 or a BY-SA Compatible License.
- **Build code**: [MIT](LICENSE-CODE), except data tables embedded in the build (tag
  labels, localized reference labels), which are CC BY-SA 4.0 like the dictionary data.
  Jitendex's build code is AGPL-3.0-or-later; Supaidex does not copy it.
- **Example sentences**: Tatoeba, CC BY 2.0 FR; per-sentence IDs and links are kept (see
  [`NOTICE.md`](NOTICE.md)).
- **Why not GPL-3.0?** GPLv3 is a software license. CC BY-SA 4.0 is the upstream data
  license and the right fit for a dictionary. CC has designated GPLv3 a BY-SA Compatible
  License (one-way), so a downstream distributor *may* license their contributions under
  GPLv3, but Supaidex does not relicense the data that way. The build tools are MIT. See
  [`docs/licensing.md`](docs/licensing.md).

Attribution requirements are in [`NOTICE.md`](NOTICE.md). If you redistribute Supaidex or
a modified version, keep the attribution and share alike.

## Contributing

Contributions are welcome: better definitions, corrections, new batches, validator rules,
and pipeline improvements. Read [`CONTRIBUTING.md`](CONTRIBUTING.md) and
[`STYLE_GUIDE.md`](STYLE_GUIDE.md) first. Every change to dictionary content must pass:

```bash
python -m supaidex.validate dist/supaidex.zip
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

Supaidex is not affiliated with Jitendex, EDRDG, Tatoeba, or Yomitan.
