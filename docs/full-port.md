# Full Jitendex port

The seed dictionary covers 3,000 sequences. The full port covers **all of Jitendex
2026.11.23.0**:

| | count |
| --- | ---: |
| term rows | 437,367 |
| real rows (with senses) | 297,779 |
| redirect rows | 139,588 |
| unique real sequences | 211,900 |
| unique redirect-only sequences | 76,318 |
| senses in real sequences | 357,120 |

## Model budget rule

Only two kinds of models are allowed for bulk work:

1. `opencode-go/deepseek-v4.1-flash` (low reasoning variant; currently Flash 1214, which
   handles low reasoning well) — the primary model for all definition batches and repairs
2. models whose name ends in `-free` (currently `opencode-go/muse-ember-1.1-free`,
   `opencode-go/subq-savant-1.4-free`; `opencode/*-free` is quota-limited while Go is
   active)

`tools/full_port.py make_session` automatically sets `variant: "low"` for
`deepseek-v4.1-flash`. At 20-32 API workers an occasional `HTTP 503 Service Unavailable`
occurs; `tools/full_port.py salvage` keeps the valid entries from partial raw output and
leaves only missing entries for retry. Use 20 workers for Tier B retries.

Never use a paid non-Flash model (Gemini, Claude, MiniMax, DeepSeek Pro, etc.); the
workspace token budget is limited and those are expensive. `tools/full_port.py generate`
rejects them. It is better to run for hours on Flash/free than to run out of tokens.

## Tooling

- `tools/full_port.py prepare` — initial full batches (only needed from scratch)
- `tools/full_port.py prepare-remaining` — batches for sequences without generated output
- `tools/full_port.py generate --tier a|b --workers N --models ...` — parallel generation
- `tools/full_port.py collect` — merge all generated outputs + seed into
  `data/full/definitions.jsonl.gz`
- `tools/full_port.py build --date YYYY-MM-DD` — stream all 437,367 rows into
  `dist/supaidex-full.zip`
- `tools/full_repair.py` — check every definition against every variant (quotes removed)
  and against Latin/symbol false positives
- `tools/full_repair.py --fix` — repair failing senses through the API, then re-run
  `merge` + `collect`
- `tools/full_edit.py` — patch the committed `data/full/definitions.jsonl.gz` directly
  (inspect with `--show`, patch with `--patch` or `--set-defs`); use this on a fresh clone
  where generated batch files are gitignored
- `tools/full_meta.py` — cached POS map from the pinned source for `qa_report.py --full`
  and `review_pack.py --full`

## Generation format

Two tiers keep output tokens low:

- **Tier A** (149,230 entries): no source examples, notes, info, xrefs, or antonyms.
  Input is a compact tuple `[sequence, term, reading, [[glosses], ...]]`; output is just
  `[sequence, [[def lines], ...]]`. No AI-invented examples are added.
- **Tier B** (59,670 entries): has source examples and/or extra fields. Output includes
  definitions `d`, paraphrases `p`, and translated notes/info/xrefs/antonyms with exact
  array counts. Source examples are preserved; no new examples are invented.

Tier A batches are 120 entries; Tier B batches are 60 entries.

## Transport

The generator uses the **OpenCode REST API** through `opencode api`:
`POST /api/session` creates a session in `/tmp/supaidex-bulk` with a minimal tool-less
`definer` agent, then `POST /api/session/{id}/generate` returns the text synchronously.
This cuts per-call input from ~14k tokens to ~600 and makes 32-way concurrency practical.
Direct HTTP calls to `opencode.ai/inference/go` are blocked because the local API key is
expired; the local service holds the working auth.

## Redirect rows

Redirect rows have no senses. Their `redirect-glossary` is already Japanese; the bare
`["target", ["redirected from X"]]` element is localized to `「X」からの転送`. The
validator accepts redirect rows in `--full` mode and checks links/images/tags/Latin.

## Result

- `dist/supaidex-full.zip`: **437,367 rows** (297,779 real + 139,588 redirect),
  **211,900 real definitions**, **176 term banks**, ~37 MB, revision `2026.12.15.2`.
- `supaidex.validate --full`: **0 errors**, 2,463 warnings (mostly homographs sharing a
  term/reading across different sequences, and numeric variants such as 三時/３時).
- `tools/full_repair.py`: final scan **0 bad senses** (started at 116, repaired 106 via
  the DeepSeek Flash API, 10 legitimate Latin/circular items fixed manually).
- Yomitan published v3 schemas (`tools/validate_yomitan.py`): **0 errors**. See
  `CHANGELOG.md` / QA log.
- Summary of build layers: Tier A 149,230 entries with compact definitions only;
  Tier B 59,670 entries with definitions + source paraphrases + notes/info/xrefs/antonyms;
  1,160 Tier A batches (`rem-batch-*`), 991 Tier B batches; 32 workers for A, 20 for B
  retries after HTTP 503 bursts; `salvage` kept valid entries from partial batches and
  retried only the rest.
- `deepseek-v4.1-flash` model update (Flash 1214) improved low-reasoning output for the
  retry batches; only low variant was used.

## Reviewing and improving the full port

No bulk definition has had semantic review yet; automated checks and repair are not
authority. For future reviewers:

```bash
python tools/qa_report.py --full --top 20 --out data/reviews/qa-report-full.md
python tools/review_pack.py --full --count 40 --seed 1 --out data/reviews/full-pack-01.md
python tools/full_edit.py --show 1514320
python tools/full_edit.py --patch /tmp/fixes.json
python tools/full_port.py build --date 2026-12-15
python -m supaidex.validate dist/supaidex-full.zip --full
python tools/full_repair.py
python tools/validate_yomitan.py dist/supaidex-full.zip
```

Baseline reports are in `data/reviews/qa-report-full-baseline.md` and
`data/reviews/full-review-pack-sample.md`. Track reviewed sequences in
`data/reviews/COVERAGE.md`. Start with the full QA flags (655 paraphrase flags, 30
new-example headword flags from seed entries, 6 repeated definitions inside entries, 2
ASCII punctuation flags) and the repeated-definition leaders, then sample by POS with
`--full`. Follow [`review-handbook.md`](review-handbook.md) for the rubric and priority
order.

## Known quality trade-offs

- Full-port definitions are generated in bulk by DeepSeek Flash; they have automated
  structural checks and a repair pass, but not the per-entry semantic review of the seed
  pilot. Use `tools/qa_report.py --full` and `tools/review_pack.py --full` to improve.
- Senses without a Tatoeba example have no example box in the full port (Jitendex
  structure preserved). The 3,000-word seed keeps generated examples for learner value.
- Homograph clusters and duplicate headword/reading warnings grow with full coverage.
- `data/full/definitions.jsonl.gz` (compressed full definitions, ~10 MB) is committed;
  generated batches/retries/raw failures in `data/full/` are gitignored. Rebuild the zip
  with `python tools/full_port.py build --date 2026-12-15`.
- Import into Yomitan and Droid Sentence Miner is still unverified on device.
