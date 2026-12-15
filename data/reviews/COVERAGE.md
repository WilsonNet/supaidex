# Review coverage ledger

Track semantic review here so future agents do not re-review the same sequences.
Update after every pack. `sequence` is the JMdict/Jitendex ID; a pack entry line should
name the reviewed sequences and link the findings report.

## Summary

| Scope | Sequences total | Semantically reviewed | Last review | Notes |
| --- | ---: | ---: | --- | --- |
| Seed (`data/definitions.json`) | 3,000 | 61 | 2026-12-14 | function words + basic vocabulary pilot |
| Full port (`data/full/definitions.jsonl.gz`) | 211,900 | 0 | — | automated checks + repair only; seed sequences overlap |

## Reviewed packs

| Date | Scope | Pack / report | Sequences | Findings (H/M/L) | Fixed | Skipped | Notes |
| --- | --- | --- | ---: | --- | ---: | ---: | --- |

## Known reviewed sequence IDs

### Seed pilot (61)

- Function words (21): see `data/reviews/review-function-words.md` for the sequence list.
- Basic vocabulary (40): see `data/reviews/review-basic-vocab.md` for the sequence list.

### Ad-hoc fixes

- Full repair sweep (2026-12-15): 116 bad senses across 107 sequences fixed (106 API,
  10 manual). This was structural/circularity/Latin repair, not semantic review; see
  `docs/full-port.md`.
