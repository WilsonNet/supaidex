# Changelog

All notable changes to Supaidex are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to
[Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added

- Initial repository: Yomitan v3 build pipeline, validator, and documentation.
- Full Jitendex port completed: 437,367 rows / 211,900 real sequences / 176 banks /
  ~37 MB (`dist/supaidex-full.zip`, revision `2026.12.15.2`), 0 project validation
  errors and 0 Yomitan schema errors. Built with DeepSeek Flash 1214 low reasoning only.
- Project renamed from AgentDex to **Supaidex** (package, CLI, zip filenames, docs, links,
  GitHub repo); seed/full `index.json` titles and HTML source markers use Supaidex.
- Online dictionary on GitHub Pages (`https://wilsonnet.github.io/supaidex/`): Astro 7 +
  Tailwind 4, `site/`; `tools/site_data.py` builds compact sharded search data (word prefix
  chunks, top single-char files, entry chunks, definition bigram buckets, lazy docs table,
  browse/pool, media); `tools/site_fonts.py` self-hosts Shippori Mincho B1 + Zen Kaku
  Gothic New slices. Search supports kanji/kana/romaji, deinflection, redirect rows, and
  definition search. Browsing features: 今日の言葉, おまかせ, 拾い読み, kana-row fore-edge
  tabs with browse lists, same-reading homophones, reading/kanji chips, definition
  snippets, focus search suggestions. Deployed by `.github/workflows/pages.yml`.
  `PRODUCT.md`, `.impeccable/surfaces/site-src-pages-index-astro.md`, `docs/site.md`,
  `docs/site-review.md` record product/search/design/review.
- Yomitan download CTA: sticky header now has a prominent flat sheet download button
  ("Yomitan 用 / 辞書をダウンロード", compact icon+辞書 on mobile) linking to
  `/supaidex/supaidex-full.zip` on every page; Pages workflow stages the freshly built
  37.5 MiB full zip into `site/public/`, and secondary nav labels/GitHub collapse at
  narrower widths so the CTA always fits.
- SEO: SSR home content, 2,266 static entry pages `/word/<seq>/` (pool + kana-row tops
  via generated `seo.json`), static popular/same-reading links, unique titles/descriptions,
  canonicals, `hreflang=ja`, Open Graph/Twitter cards + `og-image.png`, JSON-LD (`WebSite`
  + `SearchAction`, `DefinedTermSet`, `DefinedTerm`, `BreadcrumbList`, `WebPage`),
  `robots.txt`, `sitemap.xml` (2,267 URLs). Documented/audited in `docs/seo.md`.
- Full port pipeline (`tools/full_port.py`, `tools/full_repair.py`), salvage + retry
  handling, and `docs/full-port.md`.
- Review handoff for future models: `AGENTS.md`, `docs/review-handbook.md`,
  `tools/qa_report.py`, `tools/review_pack.py`. Both QA tools accept `--full` for the
  full port; `tools/full_edit.py` patches committed full definitions;
  `data/reviews/COVERAGE.md` tracks reviewed sequences; all markdown handoff docs updated
  with full-port counts, commands, rubric, and priorities.
- Seed dictionary generated from 3,000 common Jitendex sequences (3,596
  spelling/reading rows, 7,268 senses), pinned to Jitendex 2026.11.23.0.
- Japanese style guide for learner-friendly monolingual definitions.
- License and attribution notices for Jitendex, JMdict/EDRDG, Tatoeba, JmdictFurigana, and
  the bundled graphics/HanaMinA media.
- Validators: project rules plus Yomitan v3 JSON schemas.
- Generation prompt and batch workflow for LLM or human authoring.
