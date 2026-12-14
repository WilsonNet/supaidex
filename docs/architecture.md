# Architecture

## Repository layout

```
agentdex/
├── agentdex/            Python package (no runtime dependencies)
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
│   └── validate.py      Yomitan and project checks
├── data/
│   ├── source.lock.json pinned Jitendex release
│   ├── frequency.json   ranked common words (derived)
│   ├── selection.json   chosen sequences and variants
│   ├── definitions.json generated Japanese definitions
│   ├── batches/         generation inputs
│   └── generated/       generation outputs
├── docs/
├── tests/
└── dist/                built zip (gitignored)
```

## Data flow

`selection.json` identifies a *sequence* (Jitendex's JMdict entry ID) and the term/reading
rows that should share one definition set. `definitions.json` is keyed by sequence.
`build.py` reads the pinned source row for each selected row, applies the sequence's
definitions to the primary row's glossary, and copies the result to the sequence's variants.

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
agentdex.zip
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
- Merge rejects sense-count mismatches, missing examples, and overlong definitions.
- Validate is independent of the builder's assumptions: it parses the finished zip and
  checks the same invariants a Yomitan importer would.
- The source archive is pinned by SHA-256; a changed upstream cannot silently change the
  seed.

## Licensing boundary

The Python code is MIT. Dictionary data is CC BY-SA 4.0 because it is an adaptation of
Jitendex, JMdict, and Tatoeba content. `NOTICE.md` and `docs/licensing.md` define the
obligations. The build never copies text from a dictionary other than Jitendex.
