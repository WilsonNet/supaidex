# AGENTS.md — reviewing and extending Supaidex

Supaidex is an AI-generated **monolingual Japanese** dictionary in **Yomitan format 3**,
written as a learner-first port of [Jitendex](https://jitendex.org). It keeps Jitendex's
keys, readings, POS tags, deinflection rules, sense structure, notes, xrefs, antonyms,
forms tables, Tatoeba examples, media, and attribution; English glosses become Japanese
definitions and English example translations become Japanese paraphrases.

**New agent: read this file, then [`docs/review-handbook.md`](docs/review-handbook.md).**
The handbook has the data model, real failure patterns, review rubric, prompt templates,
and the full roadmap. For the bulk-port pipeline specifically, read
[`docs/full-port.md`](docs/full-port.md).

## Current state (2026-12-15)

Two artifacts share the title `Supaidex` (stable, so installing one replaces the other):

| Artifact | Scope | Data |
| --- | --- | --- |
| Seed `dist/supaidex.zip` | 3,000 common sequences / 3,596 rows / 7,268 senses / 4 banks / 5.9 MB | revision `2026.12.15.1` |
| Full `dist/supaidex-full.zip` | **all 437,367 Jitendex rows**: 297,779 real + 139,588 redirect, **211,900 real sequences**, 176 banks, 37.5 MB | revision `2026.12.15.2` |

- Full definitions are committed as `data/full/definitions.jsonl.gz` (9.8 MB, 211,900
  entries, 246,813 senses, 258,870 definition lines). Generated batches/raw outputs in
  `data/full/` are gitignored; rebuild with `tools/full_port.py build`.
- Seed source: `data/generated/*.json` + `data/batches/*.json`; merged into
  `data/definitions.json`. Full source: `data/full/definitions.jsonl.gz`; source English
  senses come from `data/batches/` + gitignored `data/full/batches/` (or read `--full`
  tools).
- Source pinned to **Jitendex 2026.11.23.0** (`data/source.lock.json`, SHA-256 verified).
  The data release lives under `stephenmk/stephenmk.github.io` releases; the
  `Jitendex/Jitendex` repo release page is stale.
- Seed validators: 0 errors, 37 warnings; Yomitan v3 schemas 0 errors.
- Full validators: **0 errors**, 2,463 warnings (most are homographs sharing a
  term/reading across different sequences + numeric variants); Yomitan v3 schemas
  **0 errors**; `tools/full_repair.py` final scan 0 bad senses.
- `pytest`: 19 passed.
- **Reviewed:** only 61 seed entries (21 function words + 40 basic vocabulary). The other
  2,939 seed entries and all 208,900 bulk full-port definitions are **not semantically
  reviewed** yet — this is the main work for future models.

## Website (GitHub Pages)

- Live dictionary: **https://wilsonnet.github.io/supaidex/** (static Astro 7 + Tailwind 4
  + vanilla TypeScript in `site/`; base path `/supaidex/`; deployed by
  `.github/workflows/pages.yml`). Generated shards/fonts are gitignored and built in CI.
- **Read [`docs/site.md`](docs/site.md) before touching site code or search data.** It
  has the search-strategy research and decision (custom sharded JSON over SQLite/Turso
  WASM; word prefix shards, entry chunks, definition bigram buckets, lazy docs table),
  shard sizes, local commands, validation checklist, and limits.
- Design records: `PRODUCT.md`, `DESIGN.md`, `.impeccable/surfaces/site-src-pages-index-astro.md`
  (direction contract: 国語辞典 fore-edge thumb index world, `seed:96535566696a4f5b`), and
  `docs/site-review.md` (critique/audit/detector findings; markdown instead of an
  Impeccable account). Keep the world: cool paper ground, indigo shell, flat five-colour
  kana tabs (藍・若竹・山吹・朱・藤), Shippori Mincho B1 headwords, platform Japanese gothic stack UI.
- Engagement requirements: keep browsing fun — 今日の言葉, おまかせ random, 拾い読み home
  picks, kana-row tabs with browse lists, same-reading homophones and reading/kanji chips
  on entries, definition-search snippets, focus example chips, `/` shortcut.
- Commands (Node 24 is required by Astro 7; pnpm 11.12; TypeScript 6):
  ```bash
  python -m supaidex.fetch_source
  python tools/full_port.py build --date 2026-12-15
  python tools/site_data.py      # site/public/dict/ (gitignored)
  python tools/site_fonts.py     # site/public/fonts/ (gitignored)
  cd site && pnpm install && pnpm dev   # /supaidex/
  pnpm check && pnpm build
  ```
  If asdf's default node is old: run commands with
  `PATH="$HOME/.asdf/installs/nodejs/24.22.1/bin:$PATH"` and pnpm at
  `~/.asdf/installs/pnpm/11.12.0/bin/pnpm`.
- Site quality gate: `pytest`; `python -m supaidex.validate dist/supaidex-full.zip --full`;
  `python tools/full_repair.py`; data sanity checks; `pnpm check && pnpm build`;
  1440x900 and 360–390 px browser passes; `impeccable detect --json --viewport ...` on
  home/search/entry/definition pages (log results in `docs/site-review.md`).
- GitHub Pages repo was renamed from AgentDex to **Supaidex**; old URLs/identifiers are
  renamed throughout (package `supaidex`, CLI `python -m supaidex`, zip names `supaidex*.zip`).
  Use `WilsonNet/supaidex` links; push over HTTPS with the gh credential helper.

## Non-negotiable rules

1. **Edit content sources, not derived artifacts.**
   - Seed: edit `data/generated/*.json`, then `python -m supaidex.merge && python -m supaidex.build`.
   - Full: edit `data/full/definitions.jsonl.gz` with `tools/full_edit.py`, then
     `python tools/full_port.py build --date YYYY-MM-DD`.
   - Never hand-edit `data/definitions.json`, `dist/*.zip`, or `term_bank_*.json`.
2. **Sequence alignment is sacred.** Do not change entry count, sense count/order, or the
   count of `notes` / `info` / `xrefs` / `antonyms`. `merge.py`, `full_repair.py`, and the
   build enforce/expect this.
3. **Example rules:**
   - Seed: `example_ja` is `null` when the source sense has examples; otherwise a new
     8–20 character sentence. Every seed sense has an example.
   - Full port: no AI-invented examples; source Tatoeba examples are preserved (with
     paraphrases), and source-less senses have no example box. Do not add examples unless
     intentionally improving a sense.
4. **No circular definitions.** The headword, reading, and all variants must not appear in
   its own definition, even inside compounds (`組み立てる`, `受け取る`) or quoted patterns
   for non-kana headwords. Full validator/repair strip quoted segments to tolerate quoted
   usage notes, so reviewers must still catch quoted circularity manually. Kana-only
   headwords ≤3 chars may quote one usage pattern.
5. **Do not copy dictionaries.** Weblio, goo辞書, コトバンク, 大辞泉, 大辞林, 新明解,
   三省堂, Wiktionary, etc. are for sense coverage only. Write original Japanese. AI
   output stays under CC BY-SA 4.0 as part of the adaptation.
6. **Licensing:** dictionary data CC BY-SA 4.0; build code MIT. Keep `NOTICE.md`,
   `LICENSE-DATA`, `licenses/OFL-1.1.txt`, `SOURCE.txt`, entry footers, and
   `graphic-attribution` blocks intact. `index.json` attribution must keep Jitendex,
   JMdict/EDRDG, Tatoeba, and JmdictFurigana credits.
7. **Model budget rule:** only `opencode-go/deepseek-v4.1-flash` (low reasoning variant;
   currently Flash 1214) and free models (`*-free`, currently
   `opencode-go/muse-ember-1.1-free`, `opencode-go/subq-savant-1.4-free`). Never use paid
   non-Flash models — they burn the workspace token budget. `tools/full_port.py generate`
   rejects any other model. Do not use free `opencode/*` quota while it is exhausted.
8. **Do not launch Android emulators.** Use the connected tablet (`c2bd6564`) if testing
   on device and restore stay-awake settings afterwards. No device was connected during
   the seed/full builds, so real-device import is still unverified.
9. **Never create or push a `v*` tag** unless the user explicitly asks for a release.

## Quick commands

```bash
# Seed build / checks
python -m supaidex.fetch_source
python -m supaidex.select_words --limit 3000
python -m supaidex.batch && python -m supaidex.merge && python -m supaidex.build --date 2026-12-15
python -m supaidex.validate dist/supaidex.zip
python tools/validate_yomitan.py dist/supaidex.zip

# Full build / checks (definitions are already committed)
python -m supaidex.fetch_source
python tools/full_port.py build --date 2026-12-15     # dist/supaidex-full.zip
python -m supaidex.validate dist/supaidex-full.zip --full
python tools/validate_yomitan.py dist/supaidex-full.zip

# Review tooling
python tools/qa_report.py --out data/reviews/qa-report-seed.md
python tools/qa_report.py --full --out data/reviews/qa-report-full.md
python tools/review_pack.py --count 40 --seed 1 --out data/reviews/pack-01.md
python tools/review_pack.py --full --count 40 --seed 1 --out data/reviews/full-pack-01.md

# Full-port repair/edit
python tools/full_repair.py                    # scan all variants; 0 = clean
python tools/full_repair.py --fix              # repair via Flash API, then merge/collect
python tools/full_edit.py --show 1514320       # inspect one full definition
python tools/full_edit.py --set-defs 1514320 --sense 1 '["…"]'
python tools/full_edit.py --patch /tmp/fixes.json

# Tests
pytest
```

## Review workflow for future models

1. Run `pytest`, both `validate` commands (seed + `--full`), `validate_yomitan.py`, and
   the relevant `qa_report.py` (`--full` for the bulk port). Fix hard errors first.
2. Choose a target:
   - Seed first if you want the highest-visibility curated words; use
     `review_pack.py`.
   - Full port for breadth; use `review_pack.py --full`. Packs are stratified by POS and
     include English source senses, generated Japanese, source examples, and notes/xrefs.
   - Read `data/reviews/qa-report-*.md` and `data/reviews/COVERAGE.md` to avoid
     re-reviewing the same sequence.
3. Spawn reviewer agents with the prompt template below. Review **meaning**: naturalness,
   learner level, sense coverage, circularity inside compounds, register, example–sense
   alignment, paraphrase faithfulness, xref/note coherence, and whether a learner can act
   on it. Automated checks cannot judge semantics.
4. Apply fixes:
   - Seed: edit `data/generated/*.json` (preserve counts) or use `full_repair.py --fix`
     for full definitions.
   - Full: `python tools/full_edit.py --patch fixes.json` for direct committed-source
     edits, or `full_repair.py --fix`.
   - Use `tools/full_port.py salvage` to preserve good entries from partial failed
     batches and create retry batches; re-run `generate` for missing sequences.
5. Rebuild and validate both affected artifacts; re-run `qa_report`.
6. Write findings to `data/reviews/` and update `docs/qa.md` review log.
7. Commit with a scoped message.

### Reviewer prompt template

```
You are reviewing Japanese definitions for Supaidex, a learner's monolingual dictionary.
Repo: /Users/wilsonneto/www/supaidex
Read STYLE_GUIDE.md, docs/generation-prompt.md, docs/review-handbook.md, and
docs/full-port.md. Review the entries in <review pack / definitions>. Compare each sense
with its English source sense (the pack includes it). Check naturalness, learner level,
sense coverage, circularity including compounds/quoted patterns, register, example
actually illustrating the sense, paraphrase faithfulness, notes/xrefs/antonyms, and
whether a JLPT N4–N2 learner could act on it. Do not edit definitions.
Write data/reviews/<name>.md: one line per finding
term#sequence:sense N — severity (high/medium/low) — problem — suggested fix
plus counts and the five worst entries.
```

### Fixer prompt template

```
You are fixing findings in Supaidex definitions.
Repo: /Users/wilsonneto/www/supaidex
Read <review report>. Apply every high and medium finding to <target>.
Do not change entry/sense counts, sequence, or notes/info/xrefs/antonyms counts.
Keep defs 1–3 lines, <=60 chars, plain form, Japanese only, no HTML/markdown.
For full-port edits use data/full/definitions.jsonl.gz or tools/full_edit.py; for seed use
data/generated/*.json and merge. If a source example illustrates another sense/register,
describe what it actually shows and clarify register in the definition; don't alter the
source sentence. Validate counts, rebuild, run validate/validate_yomitan/full_repair,
report fixed/skipped findings.
```

## Full Jitendex port

Complete: `tools/full_port.py` built `dist/supaidex-full.zip` from committed
`data/full/definitions.jsonl.gz`.

- Scope: 211,900 real sequences (246,813 primary senses) + 76,318 redirect-only
  sequences = 437,367 rows. Redirects are localized deterministically (`「X」からの転送`).
- Generation format: Tier A (149,230 entries) compact definitions only; Tier B (59,670
  entries) definitions + source paraphrases + notes/info/xrefs/antonyms. Batches: Tier A
  120 entries, Tier B 60 entries.
- Transport: OpenCode REST API (`opencode api post /api/session` then
  `/api/session/{id}/generate`) with a minimal tool-less `definer` agent in
  `/tmp/supaidex-bulk`. Cuts per-call input ~14k → ~600 tokens. Tier A used 32 workers;
  Tier B retries used 20 workers after occasional `HTTP 503` bursts. `salvage` kept valid
  entries from partial batches and created retry batches for missing ones.
- Model: DeepSeek V4.1 Flash 1214 (`opencode-go/deepseek-v4.1-flash`, session variant
  `low`) only; free models allowed by guard. No paid non-Flash models.
- Repair: started 116 bad senses → 106 fixed via Flash API → 10 technical/Latin/circular
  items fixed manually → final 0.
- Full build/validate: 0 errors, 2,463 warnings (homographs + numeric variants); Yomitan
  v3 schemas 0 errors. Senses without a Tatoeba example have no example box (Jitendex
  structure preserved); only source examples get `言い換え：` paraphrases.
- `data/full/` except `definitions.jsonl.gz` is gitignored; source zip is fetched from the
  pinned Jitendex release. `docs/full-port.md` has the recipe.

## Known open issues (priority order)

1. **Semantic review is mostly undone.** 61/211,900 sequences reviewed (seed pilot).
   Review the seed core/homographs/polysemy, then the full port using
   `review_pack.py --full` + `qa_report.py --full` (full QA baseline in
   `data/reviews/qa-report-full-baseline.md`; seed baseline in
   `data/reviews/qa-report-baseline.md`). Full QA flags currently show ~655 paraphrases
   identical/containing the source sentence, 30 seed new examples missing the headword,
   and 6 repeated definitions within entries — verify and fix.
2. **Tatoeba per-sentence authors/licences not embedded.** IDs/links kept; `NOTICE.md`
   documents the gap. Enrich with `jpn_sentences_detailed.tsv` into
   `credits-tatoeba.json` and example `data` attributes.
3. **Homograph clusters** (same term+reading, different sequences: バス ×4, パン ×4,
   あれ ×3, で ×3, タイ ×3, は/が/これ/そう/それ/だ/と/どう/ない/ね/よる ×2). Legitimate
   but need sense-order/register review; consider merging or cross-linking.
4. **Repeated generic definitions** in full QA: e.g. a wine-grape variety line ×54,
   lesser-cuckoo line ×28, Old Testament book ×27, `古い言い方。` ×16. Inspect and
   rewrite where they are the only content.
5. **Source example–sense mismatches inherited from Jitendex.** Examples like `だ` past
   with a copula example, conjunctive `が` with a subject example, sentence-final `と`
   with full `と+思う`. Clarify definition/paraphrase; don't fabricate source sentences.
6. **Full-port Latin/symbol false positives** swept; QA tools allow `記号は` symbols and
   full validator strips quoted circular checks. Keep an eye on `km`, `Pt`, `Fe`,
   `JavaScript`, `around`, `osity` style legitimate Latin — reviewers decide.
7. **On-device compatibility unverified** in Yomitan and Droid Sentence Miner. Import
   seed/full zips, test a noun, godan/ichidan verbs in て/ます form, i-adjective く-form,
   particles, internal `?query=` links, and images/media.
8. **Optional banks:** frequency (`term_meta_bank`, `frequencyMode: "rank-based"`), pitch
   accent, kanji bank. Add only if they pass Yomitan schemas and DSM import.
9. **Coverage beyond Jitendex** is not a goal: Supaidex is a port of the pinned Jitendex
   release. Update the pinned source only through `fetch_source --latest` + regenerate.

## File map

- `data/generated/` — seed Japanese source of truth (merged to `data/definitions.json`)
- `data/full/definitions.jsonl.gz` — full-port definitions source of truth (committed);
  `data/full/generated/`, `data/full/batches/`, `data/full/failed/` — gitignored pipeline
- `data/batches/` — seed English source batches; `data/full/batches/` — full English source
- `data/selection.json`, `data/core.json`, `data/frequency.json`, `data/source.lock.json`
- `supaidex/` — seed pipeline (`extract`, `transform`, `merge`, `build`, `validate`, …)
- `tools/full_port.py` — prepare/generate/salvage/collect/build full port
- `tools/full_repair.py` — full variant/Latin scanner + API repair
- `tools/full_edit.py` — direct patch of `data/full/definitions.jsonl.gz`
- `tools/full_meta.py` — cached POS map for `--full` review tools
- `tools/qa_report.py`, `tools/review_pack.py` — QA scan / stratified review packs
  (`--full` works on both)
- `tools/validate_yomitan.py` — real Yomitan v3 JSON schemas
- `site/` — Astro 7 + Tailwind 4 web dictionary (`src/pages/index.astro`,
  `src/styles/global.css`, `src/scripts/app.ts`, `public/favicon.svg`, `package.json`,
  `astro.config.mjs`, `pnpm-lock.yaml`); `site/public/dict/` and `site/public/fonts/` are
  generated/gitignored
- `tools/site_data.py` — builds sharded search data, entry chunks, definition index,
  browse/pool and media from `dist/supaidex-full.zip`
- `tools/site_fonts.py` — downloads self-hosted Google Fonts woff2 slices/CSS
- `.github/workflows/pages.yml` — Pages build/deploy workflow
- `.impeccable/` — surface briefs, review captures, detector output (working material)
- `data/reviews/` — reports, QA baselines, coverage ledger `COVERAGE.md`, sample packs
- `docs/site.md` — website architecture/search strategy/research/toolchain/checklist
- `docs/site-review.md` — site critique, audit, detector and finish-review record
- `docs/review-handbook.md` — deep review guide/roadmap
- `docs/full-port.md` — full-port recipe/result
- `docs/qa.md` — acceptance criteria and review log
- `docs/yomitan-format.md`, `docs/jitendex-structure.md`, `docs/licensing.md` — references
- `STYLE_GUIDE.md`, `docs/generation-prompt.md` — seed authoring contract

## Git

Commit as `Wilson Neto <wilsonpsn@hotmail.com>`. Remote:
`https://github.com/WilsonNet/supaidex`. Pushing a `v*` tag runs the release workflow and
should only happen on explicit request.
