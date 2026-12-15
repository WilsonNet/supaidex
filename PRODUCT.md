# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Stack

Astro 7 + Tailwind CSS 4, deployed as a static site to GitHub Pages under
`https://wilsonnet.github.io/supaidex/`. Search runs entirely in the browser over
prebuilt static data shards generated from the pinned Jitendex source and the committed
full-port definitions (`site/` + `tools/site_data.py` + `.github/workflows/pages.yml`).
The user delegated stack details, advised Astro, and explicitly requested Tailwind.

## Users

Japanese learners, Jitendex/Yomitan users, and Droid Sentence Miner users who want a fast
online lookup of Supaidex's monolingual Japanese definitions on desktop or phone without
installing a browser extension or Android app. Reviewers and contributors also use the
site to inspect entries and share links while reviewing the dictionary. Casual browsers
should be able to stumble from one word to related words just for fun.

## Product Purpose

Put the complete Supaidex dictionary (211,900 sequences / 437,367 spelling-reading rows,
Jitendex 2026.11.23.0 port) online as a fast, searchable, linkable reference. A visitor
should be able to search by kanji, kana, or romaji, read an entry with its senses,
examples, notes, cross-references, and forms, and keep exploring through word of the day,
random word, daily reading picks, kana-row browsing, same-reading homophones, and kanji /
reading shortcuts. Success means search responds immediately on a normal connection,
first load stays light, every entry has a stable shareable URL, and browsing feels
rewarding enough to read a few more words.

## Positioning

A complete, free, no-account, client-side monolingual Japanese dictionary built from
Supaidex's Jitendex-shaped data, including deinflection-aware lookup, definition search,
homophone discovery, and kana-row browsing, on purely static GitHub Pages hosting.
Unlike Jisho, it is Japanese-to-Japanese and does not depend on a server API.

## Operating Context

Static hosting on GitHub Pages (soft limits: 1 GB published site, 100 GB/month
bandwidth, 10 builds/hour, 10-minute deploy timeout). No backend, no database server,
no analytics required. Data comes from `data/source/jitendex-yomitan.zip` (pinned) and
`data/full/definitions.jsonl.gz` in the repository. The site is rebuilt when the
dictionary is updated and must remain usable on phones as well as desktop.

## Capabilities and Constraints

- Search by headword (kanji/kana), reading (kana), and romaji input converted to kana.
- Prefix/exact matching with deinflection-aware lookup (食べた → 食べる, 読んで → 読む,
  高かった → 高い, 静かだった → 静か, 来た → 来る, した → する).
- Full-text definition search over Japanese definitions/notes/info using a sharded
  character-bigram index (2+ characters per term).
- Entry view: headword, reading, part-of-speech tags, senses with definitions, notes,
  info, examples and paraphrases, xrefs, antonyms, forms/priority, source attribution.
- Browsing/engagement: 今日の言葉 (daily word), おまかせ (random), 拾い読み (daily picks on
  home), kana-row fore-edge index with 24-word browse lists, same-reading homophones from
  the index, reading/kanji search chips, clickable xrefs/antonyms, example search
  suggestions on focus, `/` shortcut.
- Shareable URLs for searches, browse rows, and entries; browser back/forward; no login.
- Complete coverage: all 211,900 real sequences (and spelling/reading rows) are
  reachable; redirect rows resolve to their target entry.
- Must work on GitHub Pages with base path `/supaidex/`, no server rewrites.
- AI-generated, pre-alpha dictionary: every page retains the warning that definitions are
  AI-generated and may be imprecise or wrong, plus CC BY-SA 4.0 attribution to
  Jitendex/JMdict/Tatoeba.
- Mobile responsiveness, keyboard accessibility, visible focus, semantic HTML, good
  contrast. Japanese typography must support kanji/kana well.

## Brand Commitments

Name: Supaidex. Honest, learner-first, dictionary-like tone; no hype and no pretending
the definitions are authoritative. Data license CC BY-SA 4.0; code MIT.

## Evidence on Hand

- `dist/supaidex-full.zip`: 37.5 MB, 176 term banks, 437,367 rows, 211,900 real
  sequences, 297,779 real rows, 139,588 redirect rows, 246,813 unique-sequence senses.
- `data/full/definitions.jsonl.gz`: 211,900 definitions, 9.8 MB compressed.
- `data/source/jitendex-yomitan.zip`: pinned Jitendex 2026.11.23.0 source (37.1 MB).
- `data/reviews/`: QA baselines and coverage ledger (693 full QA flags; mostly
  unreviewed). No usage analytics or user accounts exist.
- Repo: https://github.com/WilsonNet/supaidex.

## Product Principles

1. Fast lookup first: the search field and results are the product; every byte shipped
   earns its place.
2. Complete but honest: expose the full dictionary and its uncertainty together.
3. Static and open: everything works on GitHub Pages with no backend and no tracking.
4. Shareable and stable: entries and searches live in URLs.
5. Learner-friendly Japanese: clear hierarchy, generous reading support, examples and
   cross-references easy to scan.
6. Keep browsing rewarding: homophones, kanji/reading jumps, daily picks, daily word, and
   random word make it natural to read one more entry.

## Accessibility & Inclusion

Semantic landmarks and headings, keyboard-operable search and navigation, visible focus
states, adequate contrast for body and placeholder text, 11px minimum functional text,
reduced-motion support, responsive layout from 320 px phones through desktop, and
Japanese text set with readable line height and proper `lang="ja"` on Japanese content.
