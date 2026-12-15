# AGENTS.md — reviewing and extending AgentDex

AgentDex is an AI-generated **monolingual Japanese** dictionary in **Yomitan format 3**,
written as a learner-first port of [Jitendex](https://jitendex.org). It keeps Jitendex's
keys, readings, POS tags, deinflection rules, sense structure, notes, xrefs, antonyms,
forms tables, Tatoeba examples, media, and attribution; English glosses become Japanese
definitions and English example translations become Japanese paraphrases.

Read this file before touching the data. The deep reference is
[`docs/review-handbook.md`](docs/review-handbook.md).

## Current state

- 3,000 Jitendex sequences / **3,596 rows** / **7,268 senses** / 9,001 definition lines
- 441-word curated core in `data/core.json`; frequency ranking from Japanese Wikipedia +
  Tatoeba (`data/frequency.json`, `docs/frequency-source.md`)
- Source pinned to **Jitendex 2026.11.23.0** (`data/source.lock.json`, SHA-256 verified)
- Build: `dist/agentdex.zip` (about 5.9 MB), 4 term banks, Yomitan index `revision`
  `2026.12.14.1`, stable title `AgentDex`
- Validators: project rules **0 errors** (37 warnings: homographs with the same
  term/reading in different sequences, and decimal points such as `1.8`)
- Yomitan published v3 JSON schemas: **0 errors**
- `pytest`: 19 passed

## Non-negotiable rules

1. **Edit source generated files, not derived artifacts.** Content lives in
   `data/generated/*.json`. Never hand-edit `data/definitions.json`, `dist/agentdex.zip`,
   or `term_bank_*.json`. Change generated data, then run
   `merge → build → validate`.
2. **Sequence alignment is sacred.** Do not change entry count, sense count/order, or the
   count of `notes` / `info` / `xrefs` / `antonyms`. `merge.py` rejects drift.
3. **`example_ja` rule:** `null` when the source sense has examples (keep the Tatoeba
   sentence); a new 8–20 character sentence when the source has none.
4. **No circular definitions.** The headword, reading, and all variants must not appear in
   its own definition. Kana-only headwords up to 3 characters may quote one usage pattern
   in `「」`; kanji headwords may not. Automated checks cannot see every compound
   (e.g. `立てる` inside `組み立てる`, `って` inside `言っている`).
5. **Do not copy dictionaries.** Weblio, goo辞書, コトバンク, 大辞泉, 大辞林, 新明解,
   三省堂, Wiktionary, etc. are reference material for sense coverage only. Write original
   Japanese. AI output must stay under CC BY-SA 4.0 as part of the adaptation.
6. **Licensing:** dictionary data is CC BY-SA 4.0; build code is MIT. Keep `NOTICE.md`,
   `LICENSE-DATA`, `licenses/OFL-1.1.txt`, `SOURCE.txt`, entry footers, and
   `graphic-attribution` blocks intact. `index.json` attribution must keep Jitendex,
   JMdict/EDRDG, Tatoeba, and JmdictFurigana credits.
7. **Do not launch Android emulators.** If testing on device, use the connected tablet
   (`c2bd6564`) and restore stay-awake settings afterwards. No device was connected during
   the seed build, so on-device import is still unverified.
8. **Never create or push a `v*` tag** unless the user explicitly asks for a release.

## Pipeline

```bash
# source is data/source/jitendex-yomitan.zip (fetched + hash-checked)
python -m agentdex.fetch_source
python -m agentdex.select_words --limit 3000
python -m agentdex.batch
python -m agentdex.merge
python -m agentdex.build --date 2026-12-14
python -m agentdex.validate dist/agentdex.zip
python tools/validate_yomitan.py dist/agentdex.zip
pytest
```

- `tools/make_todo.py` builds `data/todo/batch-NNN.json` for entries without generated
  output; agents write `data/generated/todo-batch-NNN.json`.
- `tools/qa_report.py` finds systematic risks (repeated definitions, register-only lines,
  quoted headwords, new examples missing the headword, source-sentence paraphrases,
  homograph clusters). Baseline: `data/reviews/qa-report-baseline.md`.
- `tools/review_pack.py --count 40 --seed N` writes a stratified reviewer pack.

## Review workflow for future models

1. Run `pytest`, `agentdex.validate`, `tools/validate_yomitan.py`, and
   `tools/qa_report.py`. Fix errors first.
2. Generate a review pack:
   `python tools/review_pack.py --count 40 --seed <N> --out data/reviews/pack-<N>.md`.
   For broad coverage, target untouched entries first. See `docs/review-handbook.md` for
   the stratified sampling plan and a coverage tracker.
3. Spawn reviewer agents with the prompt template below. Review **meaning**, not format:
   naturalness, learner-friendliness, sense coverage, circularity inside compounds,
   register, example-sense alignment, paraphrase faithfulness.
4. Spawn fixer agents (or edit yourself) to apply the report. Edit only
   `data/generated/*.json`, preserving counts.
5. Re-run `merge → build → validate → validate_yomitan → pytest`. Re-run `qa_report.py`.
6. Write findings to `data/reviews/` and update `docs/qa.md` review log.
7. Commit with a scoped message.

### Reviewer prompt template

```
You are reviewing Japanese definitions for AgentDex, a learner's monolingual dictionary.
Repo: /Users/wilsonneto/www/agentdex
Read STYLE_GUIDE.md, docs/generation-prompt.md, and docs/review-handbook.md.
Review the entries in <pack file or generated files>. For each sense compare the generated
Japanese against the English source sense (data/batches/*.json) and check:
naturalness, learner level, sense coverage, circularity (including inside compounds and
quoted patterns), register, example actually illustrating the sense, paraphrase
faithfulness, xrefs/notes/antonyms, and whether a learner could act on it.
Do not edit generated files. Write findings to data/reviews/<name>.md as:
term#sequence:sense N — severity (high/medium/low) — problem — suggested fix
Sort high first, summarize counts, and name the worst five entries.
```

### Fixer prompt template

```
You are fixing findings in AgentDex generated entries.
Repo: /Users/wilsonneto/www/agentdex
Read <review report>. Apply every high and medium finding to <generated files>.
Do not change entry/sense counts, sequence, or notes/info/xrefs/antonyms counts.
Do not change the example_ja null-vs-string rule.
Keep defs 1–3 lines, <=60 chars, plain form, Japanese only, no HTML/markdown.
If a source example illustrates a different sense/register than the definition, describe
what the example actually shows and clarify the register in the definition; do not change
the source sentence.
Validate JSON parses and counts; report fixed/skipped findings.
```

## Full Jitendex port (in progress)

The full port uses `tools/full_port.py`:

```bash
python tools/full_port.py prepare-remaining   # batches for sequences not yet generated
python tools/full_port.py generate --tier a --workers 32 --models opencode-go/deepseek-v4.1-flash
python tools/full_port.py generate --tier b --workers 16 --models opencode-go/deepseek-v4.1-flash
python tools/full_port.py collect             # data/full/definitions.jsonl.gz
python tools/full_port.py build --date 2026-12-14   # dist/agentdex-full.zip
python -m agentdex.validate dist/agentdex-full.zip --full
python tools/full_repair.py                   # scan variant circularity / Latin issues
python tools/full_repair.py --fix             # repair via API, then merge + collect again
```

- **Model budget rule:** only `opencode-go/deepseek-v4.1-flash` (low reasoning variant;
  currently Flash 1214) and free models (`*-free`, currently
  `opencode-go/muse-ember-1.1-free`, `opencode-go/subq-savant-1.4-free`). Never use paid
  non-Flash models; they burn the workspace token budget. The `generate` command rejects
  any other model.
- Use 20 workers for Tier B (32 triggers occasional local `HTTP 503` failures). Re-run
  `generate` to retry pending batches; `salvage` preserves good entries from partials.
- The generator uses the OpenCode REST API (`opencode api post /api/session/.../generate`)
  with a minimal tool-less `definer` agent in `/tmp/agentdex-bulk/.opencode/opencode.json`.
  This cuts per-call input from ~14k tokens to ~600 tokens.
- Tier A = entries without source examples/notes/info/xrefs/antonyms (compact
  `[sequence, term, reading, [[glosses], ...]]` input, definitions only).
- Tier B = entries with source examples or extra glosses (definitions + paraphrases and
  translated notes/info/xrefs/antonyms).
- Full entries without a Tatoeba example intentionally have no example box (Jitendex
  structure preserved); only source examples get the `言い換え：` paraphrase line.
- `data/full/` is intermediate and not committed; the deliverable is
  `dist/agentdex-full.zip` plus the seed repository data.
- Current scope: 211,900 real sequences + 76,318 redirect sequences = 437,367 rows.
  Redirect rows are localized deterministically (`「X」からの転送`).

## Known open issues (priority order)

1. **Most entries are unreviewed.** Only 21 function-word entries (133 senses) and 40 basic
   vocabulary entries (170 senses) received semantic review + fixes; the 3,000-word seed's
   other entries and the **208,900 full-port definitions** (`data/full/`) are bulk-generated
   with automated checks only. Start with the seed; then review the full port by POS/
   homograph/example risk using `tools/review_pack.py` on full definitions.
2. **Paraphrase faithfulness.** `qa_report.py` flags 8 paraphrases that repeat the source
   sentence; the checker is lexical. A model should judge every paraphrase against its
   source sentence and sense.
3. **New examples may miss the headword** (14 heuristic flags; many are valid inflected or
   katakana variants). Verify each, then improve the heuristic.
4. **Tatoeba per-sentence authors/licences are not embedded.** IDs and links are kept;
   `NOTICE.md` documents the gap. Enrich from Tatoeba's `jpn_sentences_detailed.tsv`
   into `credits-tatoeba.json` and example `data` attributes.
5. **Homograph clusters** (same term+reading, different sequence: バス ×4, パン ×4, あれ ×3,
   で ×3, タイ ×3, は ×2, が ×2, これ ×2, そう ×2, それ ×2, だ ×2, と ×2, どう ×2,
   ない ×2, ね ×2, よる ×2). Legitimate, but each cluster needs sense-order and register
   checks; consider merging same-term/reading sequences or cross-linking them.
6. **Repeated generic definitions.** `古い言い方。` (14 entries), `中国語の読みとして使う。`
   (10), and a few short vague lines. Inspect and rewrite where they are the only content.
7. **Example–sense mismatches inherited from Jitendex.** Some Tatoeba examples do not
   illustrate the sense (e.g. `だ` past auxiliary with a copula example; conjunctive `が`
   with a subject example; sentence-final `と` with a full `と+思う` example). Clarify
   in the definition/paraphrase; do not fabricate a replacement source sentence.
8. **On-device compatibility** is unverified in Yomitan and Droid Sentence Miner. Import
   the zip, test a noun, godan/ichidan verbs in て/ます form, an i-adjective in く-form,
   a particle, an internal `?query=` link, and images.
9. **Coverage expansion** beyond the seed: Jitendex has 437,367 rows / 29,695 `★` rows.
   Extend selection, batches, retries, merge, and re-validate. Keep Jitendex structure.
10. **Optional banks:** frequency (`term_meta_bank`, `frequencyMode: "rank-based"`), pitch
    accent, kanji bank. Add only if they do not break Yomitan schema/DSM import.

## File map

- `data/generated/` — generated Japanese (source of truth for content)
- `data/batches/` — English source batches, one sense list per sequence
- `data/selection.json`, `data/core.json`, `data/frequency.json`, `data/source.lock.json`
- `agentdex/` — pipeline (`extract`, `transform`, `merge`, `build`, `validate`, …)
- `tools/` — `qa_report.py`, `review_pack.py`, `make_todo.py`, `validate_yomitan.py`
- `data/reviews/` — review reports, QA baseline, sample packs
- `docs/review-handbook.md` — deep review guide and full roadmap
- `docs/qa.md` — acceptance criteria and review log
- `STYLE_GUIDE.md`, `docs/generation-prompt.md` — authoring contract
- `docs/yomitan-format.md`, `docs/jitendex-structure.md`, `docs/licensing.md` — references

## Git

Commit as `Wilson Neto <wilsonpsn@hotmail.com>`. Remote:
`https://github.com/WilsonNet/agentdex`. Pushing a `v*` tag runs the release workflow and
should only happen on explicit request.
