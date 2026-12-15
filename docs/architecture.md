# Architecture

## Repository layout

```
supaidex/
├── supaidex/            Python package (no runtime dependencies)
│   ├── source.py        pinned Jitendex download, bank iteration
│   ├── structured.py    Yomitan structured-content helpers
│   ├── extract.py       Jitendex row → translatable model
│   ├── transform.py     generated Japanese → rebuilt glossary
│   ├── tags_ja.py       POS/misc/priority tag localization
│   ├── select_words.py  frequency ranking and seed selection
│   ├── batch.py         batch packing
│   ├── generate.py      OpenAI-compatible generation
│   ├── merge.py         batch outputs → definitions.json
│   ├── build.py         definitions + Jitendex → Yomitan zip
│   └── validate.py      Yomitan and project checks (--full for full port)
├── tools/
│   ├── full_port.py     full Jitendex port prepare/generate/salvage/collect/build
│   ├── full_repair.py   full-port variant/Latin scanner + API repair
│   ├── full_edit.py     patch committed full definitions JSONL
│   ├── full_meta.py     cached POS map for full-port review tools
│   ├── qa_report.py     systematic risk flags (--full for all definitions)
│   ├── review_pack.py   stratified review packs (--full)
│   ├── site_data.py     web dictionary data shards/entries/definition index/media
│   ├── site_fonts.py    self-hosted Japanese font slices for the site
│   └── validate_yomitan.py  real Yomitan v3 schema check
├── site/                Astro 7 + Tailwind 4 GitHub Pages site
│   ├── src/pages/index.astro   shell/search UI/footer
│   ├── src/styles/global.css   tokens + dictionary components
│   ├── src/scripts/app.ts      client search, deinflection, views, explore
│   └── public/favicon.svg      generated dict/fonts are gitignored
├── data/
│   ├── source.lock.json pinned Jitendex release
│   ├── frequency.json   ranked common words (derived)
│   ├── selection.json   chosen sequences and variants
│   ├── definitions.json generated seed definitions (derived from data/generated/)
│   ├── batches/         seed generation inputs
│   ├── generated/       seed generation outputs
│   ├── full/
│   │   ├── definitions.jsonl.gz  committed full definitions (211,900 entries)
│   │   ├── batches/     full-tier source inputs (gitignored)
│   │   └── generated/   full outputs (gitignored)
│   └── reviews/         QA baselines, review packs, reports, COVERAGE.md
├── docs/
├── tests/
└── dist/                built zips (gitignored)
```

## Data flow

**Seed:** `selection.json` identifies a *sequence* (Jitendex's JMdict entry ID) and the
term/reading rows that should share one definition set. `definitions.json` is keyed by
sequence. `build.py` reads the pinned source row for each selected row, applies the
sequence's definitions to the primary row's glossary, and copies the result to the
sequence's variants.

**Full port:** `tools/full_port.py build` streams the pinned source, applies
`data/full/definitions.jsonl.gz` by sequence (with source examples/notes/xrefs/antonyms
preserved), localizes redirect rows (`「X」からの転送`), drops unmatched variant example
boxes when the variant row has a different example count, and writes
`dist/supaidex-full.zip` with 176 banks. It does not depend on the gitignored generated
batches; edit the committed JSONL with `tools/full_edit.py` and rebuild.

## Website

The static web dictionary in `site/` consumes the built full zip via `tools/site_data.py`.
It does not add dictionary content: it regenerates browser search shards (word/reading
prefix chunks, single-char top files), entry chunks, definition bigram buckets, browse
rows, the random pool, and media. `tools/site_fonts.py` fetches self-hosted font slices.
GitHub Pages builds and deploys it through `.github/workflows/pages.yml`; see
[`docs/site.md`](site.md) for search strategy research, shard sizes, commands, and limits,
and [`DESIGN.md`](../DESIGN.md) for the visual system.

Why sequences: Jitendex emits one row per spelling/reading (見る, 観る, みる). Generating a
definition per row would duplicate work and risk contradictions. The primary row's glossary
contains the forms table for the whole family, so variants stay coherent.

## What is preserved from Jitendex

| Element | Treatment |
| --- | --- |
| `term`, `reading` | copied |
| `definitionTags` | tag names localized (★, 優先表記, …) |
| `rules` | copied, so deinflection works |
| `score`, `sequence`, `termTags` | copied |
| sense groups, numbered senses | copied |
| part-of-speech / misc tag spans | `data.code` kept, label and title localized |
| glossary `ul > li` lines | replaced with Japanese definitions |
| example sentence A (Japanese, ruby, keyword) | copied verbatim |
| example sentence B (English translation) | replaced with `言い換え：…` |
| sense notes | translated |
| xref / antonym boxes and links | structure and link copied; label and gloss localized |
| forms table | copied verbatim (already Japanese) |
| attribution footer (JMdict, Tatoeba) | copied verbatim |
| `styles.css` | copied from Jitendex |

## Yomitan output

```
supaidex.zip
├── index.json          title, format 3, sequenced, ja/ja, license attribution
├── styles.css          Jitendex CSS
├── tag_bank_1.json     localized priority/form tags
├── term_bank_N.json    [term, reading, definitionTags, rules, score, glossary, sequence, termTags]
├── NOTICE.md           attribution and bundled-media notes
├── LICENSE-DATA        CC BY-SA 4.0
├── licenses/OFL-1.1.txt
└── jitendex/           graphics + HanaMinA glyphs referenced by glossary image nodes
```

Term banks split at 2,500 rows or 4.5 MB, whichever comes first. Rows are sorted by
sequence then term. Zip entries use a
fixed timestamp and deflate level 9 for reproducible builds.

`sequenced: true` tells Yomitan that rows sharing a sequence are alternative forms. Each
variant row carries the same glossary as its primary row, so a lookup of 観る still shows
the 見る definitions.

## Failure boundaries

- Extraction and transformation never invent structure; if a source shape is unknown, the
  builder raises instead of silently dropping content.
- Merge rejects sense-count mismatches, missing examples, and overlong definitions (seed).
  Full normalization enforces the same counts for notes/info/xrefs/antonyms/paraphrases
  and allows source-less senses to have no example.
- Validate is independent of the builder's assumptions: it parses the finished zip and
  checks the same invariants a Yomitan importer would (`--full` allows redirect rows and
  example-less senses and strips quoted text in the circular check). Reviewers still catch
  quoted circularity and semantic issues.
- The source archive is pinned by SHA-256; a changed upstream cannot silently change the
  seed or the full port.

## Licensing boundary

The Python code is MIT. Dictionary data is CC BY-SA 4.0 because it is an adaptation of
Jitendex, JMdict, and Tatoeba content. `NOTICE.md` and `docs/licensing.md` define the
obligations. The build never copies text from a dictionary other than Jitendex.
