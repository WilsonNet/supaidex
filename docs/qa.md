# Quality assurance

## Acceptance criteria

Two artifacts are built: the **seed** (`dist/agentdex.zip`, 3,000 sequences) and the
**full port** (`dist/agentdex-full.zip`, all 437,367 Jitendex rows / 211,900 real
sequences). A release candidate must satisfy:

1. `pytest` passes.
2. `python -m agentdex.validate dist/agentdex.zip` reports 0 errors (or
   `python -m agentdex.validate dist/agentdex-full.zip --full` for the full port).
3. `python tools/validate_yomitan.py <zip>` reports 0 schema errors (takes ~15 minutes for
   the full 176-bank zip).
4. Every generated entry covers the Jitendex sense count exactly.
5. No definition contains its own headword, reading, or variant (quoted patterns are
   checked manually in review; `--full` tolerates quoted usage notes in the validator).
6. Seed: every sense has an example and a Japanese paraphrase. Full port: source Tatoeba
   examples have paraphrases; source-less senses have no example box (expected).
7. No English text remains outside attribution footers and allowed `記号は` symbol lines.
8. A sample of at least 10% of entries is read by a human or a reviewer agent, stratified
   by part of speech: nouns, verbs, adjectives, adverbs, particles/auxiliaries, counters,
   expressions, names. Current status: 61/211,900 sequences (seed pilot only).
9. The zip imports into Yomitan and Droid Sentence Miner; lookups work for a noun, a verb,
   an inflected verb, an adjective, and a particle. **Not yet verified on device** (no
   device was connected during the seed/full builds).

## Automated checks

`agentdex/validate.py` is the executable form of the list above. It reports errors and
warnings separately; warnings do not block a release but must be reviewed. Full-port
baseline: 0 errors, 2,463 warnings (largely legitimate homograph term/reading pairs across
sequences and numeric variants).

`tools/validate_yomitan.py` downloads Yomitan's published v3 JSON schemas and validates
`index.json`, every term bank, and every tag bank against them. This is the closest thing to
a real Yomitan import without launching the extension. Full-port result: 0 errors.

Full-port review/repair commands:

```bash
python tools/full_repair.py                       # scan all variants; 0 bad senses expected
python tools/qa_report.py --full --out data/reviews/qa-report-full.md
python tools/review_pack.py --full --count 40 --seed 1 --out data/reviews/full-pack-01.md
python tools/full_edit.py --show 1514320          # inspect/patch committed full definitions
```

Additional checks worth running manually:

```bash
# duplicate headwords that are not sequenced variants
python - <<'PY'
import json, zipfile, collections
z = zipfile.ZipFile("dist/agentdex.zip")
rows = []
for n in z.namelist():
    if n.startswith("term_bank_"):
        rows += json.loads(z.read(n))
by_term = collections.defaultdict(set)
for r in rows:
    by_term[r[0]].add(r[1])
for term, readings in by_term.items():
    if len(readings) > 1:
        print(term, readings)
PY
```

- **Sense sanity**: for the 200 most common words, read the definitions and ask whether a
  learner could use the word correctly after reading them.
- **Basic-word pass**: 歩く, 食べる, 見る, する, ある, いる, いい, は, が, を, に, で,
  人, 物, こと, 行く, 来る, 帰る, 大きい, 小さい, 暑い, 寒い.
- **Function-word pass**: particles, auxiliaries, conjunctions, counters, demonstratives.
- **Polysemy pass**: かける, とる, あう, あげる, もらう, くれる, つく, きる, よる.
- **Register pass**: 古語, 方言, 話し言葉, 差別語.

## Reviewer checklist

For each sampled entry:

- [ ] definition does not repeat the headword, reading, or any variant (including compounds/quotes)
- [ ] sense count and order match Jitendex
- [ ] definitions are understandable without another dictionary
- [ ] part of speech matches the definition pattern
- [ ] every example actually uses the headword in the defined sense (full-port source-less
      senses have no example box — not a defect)
- [ ] paraphrase explains the example, not just repeats it (full baseline: 655 flags to audit)
- [ ] notes, xrefs, antonyms are translated and still link correctly
- [ ] no machine-translation tone, no copied phrasing
- [ ] forms/priority tags preserved

## Known limitations

- **Partial coverage in the seed only.** The seed covers a ranked subset of common `★`
  entries (3,000 sequences). The full port covers all 437,367 Jitendex rows; use it for
  breadth. Neither is semantically reviewed beyond the seed pilot.
- **No native-speaker review of every entry.** Spot checks only; 208,900 bulk full-port
  definitions passed automated checks and repair, not semantic review.
- **Sense alignment is inherited.** If Jitendex merges or splits a sense, AgentDex does the
  same. Definitions cannot recover a distinction the source does not make.
- **Example paraphrases are AI rewrites.** They are not translations and may miss nuance.
  Full QA baseline found 655 paraphrases that repeat/contain the source sentence.
- **No audio, pitch accent, or frequency metadata.** These can be added as separate banks.
- **Names and proper nouns** are underrepresented in the seed ranking (included in full).
- **Domain vocabulary** (medicine, law, engineering) is only as good as the source entry
  and the generation prompt; bulk definitions may be terse or miss nuance.
- **Full-port example policy:** senses without a Tatoeba example have no example box.
- **On-device compatibility** with Yomitan and Droid Sentence Miner is still unverified.
- **Repeated generic definitions** in the full port need review (see
  `data/reviews/qa-report-full-baseline.md`).

## Review log

| Scope | Reviewer | Date | Findings | Status |
| --- | --- | --- | --- | --- |
| Function words (21 entries, 133 senses) | reviewer agent | 2026-12-14 | 11 high, 19 medium, 12 low | high/medium fixed; low fixed where unambiguous |
| Basic vocabulary (40 entries, 170 senses) | reviewer agent | 2026-12-14 | 5 high, 22 medium, 21 low | high/medium fixed; low fixed where unambiguous |
| Full build (3,000 sequences) | automated | 2026-12-14 | 0 errors, Yomitan schema 0 | accepted as pre-alpha |
| Full Jitendex port (437,367 rows / 211,900 real definitions) | automated + repair | 2026-12-15 | 0 errors, 2,463 warnings, Yomitan schema 0, 0 repair-scan failures | accepted as pre-alpha; bulk definitions not semantically reviewed |

The generated batches were produced before the final selection cut. They are merged by
`sequence`, not by batch name, so the stale batch labels do not affect the build; the review
report in `data/reviews/` records the exact sequences.

### Findings that changed the pipeline

- Frequency ranking replaced with a Japanese Wikipedia + Tatoeba ranking
  (`docs/frequency-source.md`); the first wordfreq ranking promoted rare kanji through
  particle readings.
- A curated `data/core.json` now guarantees basic verbs and function words.
- One row per `(term, reading, sequence, definitionTags)` is enforced; duplicate
  headword/reading across different sequences is a warning, not an error.
- Bank splitting is by rows **and** bytes (2,500 rows / 4.5 MB), after a 7.4 MB bank
  exceeded the 5 MB budget.
- Kana-only headwords up to three characters may quote themselves once in a usage pattern;
  kanji headwords may not.
- `definitionTags` and tag-bank names are localized together.

## Failure patterns to watch

- **Circular definition**: 猫 → 猫という動物. The validator catches exact repeats, not
  paraphrases of the same word (for example 走る → 走ること). Reviewers must catch those.
- **Synonym swap**: 大きい → 大い. Technically not circular, useless to a learner.
- **Over-narrow definition**: 車 → 人が運転する四輪の乗り物. It excludes buses and trains.
- **Over-broad definition**: 車 → 移動するもの. It includes everything.
- **Register mismatch**: defining a casual word with literary Japanese, or the reverse.
- **Example does not use the sense**: かける example uses "telephone" while the definition
  is "to hang".
- **English leak**: "e.g.", "usually", "See also" left in a note.
