# AgentDex review handbook

This file is the deep reference for future models that improve AgentDex. `AGENTS.md` is
the short operational checklist; this file explains the data model, the failure modes we
actually hit, what the automation can and cannot see, and a concrete plan for reviewing and
expanding the dictionary.

## 1. What AgentDex is

AgentDex is an **AI-generated monolingual Japanese dictionary** in Yomitan format 3, built
as a learner-first port of Jitendex 2026.11.23.0.

- 3,000 common Jitendex sequences, 3,596 spelling/reading rows, 7,268 senses.
- 441 core words in `data/core.json` (particles, auxiliaries, basic verbs, adjectives,
  counters, everyday nouns) are always included regardless of frequency rank.
- Definitions, notes, paraphrases, and xref/antonym glosses are Japanese. Source English
  glosses and English example translations never reach the built zip.
- Jitendex structure is preserved: Jitendex terms/readings, `definitionTags`, deinflection
  `rules`, sense groups, ①②③ numbering, POS tags, notes, xrefs, antonyms, forms tables,
  Tatoeba examples (Japanese with ruby/keyword highlight), images, attribution footers.
- Data license: CC BY-SA 4.0 (inherited from Jitendex). Build code: MIT. The dictionary is
  an adaptation and must remain CC BY-SA 4.0 or a BY-SA Compatible License.

Why it is pre-alpha: the definitions are generated, only a small pilot received semantic
review, and most entries have not been read by a human or a reviewer model.

## 2. Source of truth and data flow

```
data/source/jitendex-yomitan.zip      pinned Jitendex archive (gitignored)
        │
data/selection.json  ────────────────► 3,000 chosen sequences + variant rows
data/frequency.json                    jawiki+Tatoeba ranking (10,000 headwords)
data/core.json                         always-included core vocabulary
        │
data/batches/batch-NNN.json            English source senses per entry (77 batches)
        │  generator agents / API
data/generated/*.json                  Japanese output, one object per sequence
        │  merge
data/definitions.json                  merged, validated (derived; edit sources instead)
        │  build + Jitendex structure + media
dist/agentdex.zip                      Yomitan dictionary (derived)
```

Rules that follow from this:

1. **Edit `data/generated/*.json`, not `data/definitions.json`.** `merge.py` rebuilds
   `definitions.json` from generated files. Editing definitions directly is lost on the
   next merge.
2. **Find the sequence first.** `merge.py` keys everything by `sequence` (JMdict/Jitendex
   entry ID), never by batch file name or term alone. Generated files whose names do not
   match current batches still merge correctly (the seed's `batch-001/002` are examples).
3. **One generated sense per source sense, in order.** `merge.py` checks `len(senses)`,
   `notes`, `info`, `xrefs`, `antonyms`, and paraphrase counts against `data/batches/`.
4. **Variants share their primary row's glossary.** If you fix a primary entry, variant
   rows for the same sequence inherit the fix. Definitions must avoid the headword,
   reading, and **all variants**.

### Generated entry schema

```json
{
  "sequence": 1514320,
  "term": "歩く",
  "senses": [
    {
      "defs": ["足を交互に動かして、地面を進む。"],
      "notes": [],
      "example_ja": null,
      "example_paraphrases": ["歩いて行きますか。それともバスで行きますか。"],
      "info": [],
      "xrefs": [],
      "antonyms": []
    }
  ]
}
```

- `defs`: 1–3 strings, plain form, ≤60 Japanese characters, no circular headword.
- `notes` | `info` | `xrefs` | `antonyms`: one Japanese string per source box, same order
  and count; `[]` if none.
- `example_ja`: `null` iff the source sense has examples. Otherwise a new 8–20 character
  sentence that uses the headword. The build inserts it as a Jitendex example box.
- `example_paraphrases`: one line per source example, or one for a new example. The build
  prefixes `言い換え：`.

Jitendex source edge cases handled by the pipeline:

- A sense can have **multiple examples** (687 in Jitendex's `★` rows). All paraphrases are
  emitted, one per example.
- `info-gloss` boxes (Explanation / Literally / Figuratively) have their own list.
- A few senses have no glossary node and put the meaning in an `info-gloss` box; the
  extractor uses that as the source defs.
- Special reading annotations (`はつねつ only`) become `のみ`; `Language of Origin` becomes
  `語源`; graphics and HanaMinA glyphs are copied from Jitendex.
- `definitionTags` and tag-bank names are localized together (`★`, `優先表記`, `旧字体`, …).
- Redirect entries (no senses) are not selected; if selection ever includes one, build
  skips it.

## 3. Review layers

### Layer 1 — automated gates (run every time)

```bash
pytest
python -m agentdex.validate dist/agentdex.zip
python tools/validate_yomitan.py dist/agentdex.zip
python tools/qa_report.py --top 20 --out data/reviews/qa-report-baseline.md
```

`agentdex.validate` checks:

- index fields, numeric revision, stable title, bank numbering, bank row/byte budgets
- 8-element rows, localized tag names exist in tag bank, allowed deinflection rules
- every sense has 1–3 defs ≤60 chars, at least one example, `言い換え：` paraphrase
- no exact headword/reading in defs (kana-only ≤3 may quote one pattern)
- no Latin prose outside attribution/forms/lang-source/example A/graphic attribution
- image paths resolve in the zip, link hrefs are internal/http(s), data values are strings
- no duplicate `(term, reading, sequence, definitionTags)` rows; sense-count alignment

`tools/validate_yomitan.py` downloads Yomitan's real v3 schemas and validates `index.json`,
all term banks, all tag banks. It uses `fastjsonschema` because pure `jsonschema` is
exponentially slow on the recursive glossary schema.

Current baseline: **0 errors**, 37 warnings (homograph term/reading duplicates, decimals
like `1.8`). Warnings are not failures but are review leads.

### Layer 2 — systematic risk report (`tools/qa_report.py`)

`qa_report.py` looks for patterns that automation in `validate.py` does not:

| code | meaning | baseline |
| --- | --- | ---: |
| `new_example_missing_headword` | new example does not contain term/reading/variant/stem; often a false positive from inflection or katakana variant | 14 |
| `paraphrase_is_source_sentence` | paraphrase repeats or contains the source Japanese sentence | 8 |
| `register_only_definition` | all defs are register labels | 0 |
| `quoted_headword` | non-kana headword quoted in its own definition (should be 0; single-char terms are exempt) | 0 |
| `latin_in_*`, `long_*`, `count_drift`, `sense_count_drift`, `missing_new_example` | hard errors | 0 |
| repeated definitions | same line across unrelated entries | `古い言い方。` 14, `中国語の読みとして使う。` 10, others ≤3 |
| homograph clusters | same term+reading in different sequences | 20+ clusters |

Treat this report as **leads**, not verdicts. A repeated definition can be legitimate
(e.g. 音読み entries); a "missing headword" can be an inflected form or variant.

### Layer 3 — semantic / pedagogical review (models/humans)

This is the work that matters now. Use `tools/review_pack.py`:

```bash
python tools/review_pack.py --count 40 --seed 1 --out data/reviews/pack-01.md
python tools/review_pack.py --count 40 --seed 2 --only verbs,function --out data/reviews/pack-02.md
```

The pack is stratified by part of speech and includes the English source sense, generated
Japanese, source example/new example, paraphrase, and notes/xrefs/antonyms. A reviewer
reads it and reports findings.

### Layer 4 — compatibility / device

- Yomitan schema validation passes, but a real Yomitan import is still useful.
- Droid Sentence Miner import test (tablet `c2bd6564`) was never run because no device was
  connected. Test: noun, godan verb て-form, ichidan verb ます-form, i-adjective く-form,
  particle, an internal `?query=` link, and an entry with an image.
- Do not start an emulator. Ask the user to connect/unlock the tablet if needed.

### Layer 5 — licensing

- Keep `NOTICE.md`, `LICENSE-DATA`, `licenses/OFL-1.1.txt`, `SOURCE.txt`, entry footers,
  `graphic-attribution`, and the `jitendex/` media.
- Never copy text from another dictionary.
- Tatoeba per-sentence author/licence is still an open gap (IDs/links are preserved;
  authors are on the linked sentence page). See `NOTICE.md` and `docs/licensing.md`.

## 4. Semantic review rubric

Severity:

- **high** — wrong meaning, misleading register, merged/dropped sense, circular definition,
  example that contradicts the definition, dialect mislabelled, content that would teach a
  learner the wrong word.
- **medium** — unnatural or vague Japanese, overly narrow/broad definition, weak example,
  paraphrase adds or loses a fact, machine-translation tone.
- **low** — style, departure from the plain-form/pattern preference, a better wording.

Per sense, check:

1. **Meaning vs source.** Compare the generated `defs` with the English source sense. Does
   it cover the same meaning without adding a new one? Are polysemous senses in order?
2. **Circularity.** Headword, reading, and all variants must be absent from `defs`, even
   inside compounds (`組み立てる`, `受け取る`, `言っている`) and quoted patterns for
   non-kana headwords. Single-character terms are validator-exempt; still avoid them where
   natural.
3. **Learner language.** JLPT N4–N2 vocabulary, common kanji, short sentences, concrete
   action/object/function. No synonym swaps (`大きい → 大い`), no dictionary-copy tone.
4. **Breadth.** Not too narrow (`学校 → 小学校だけ`) or too broad (`車 → 移動するもの`).
5. **Part of speech.** Does the definition pattern match the tag (verb → verb, noun → こと/
   もの/人/所, particle → function + pattern, counter → what it counts)?
6. **Register.** Archaic/dialect/casual/polite/female/male labels must match the source
   `pos` tags and example. `が` (seq 2872273) is Tosa, not Kyushu; `日(んち)` is Hiroshima
   dialect, not general casual speech; `ます` is politeness, not honorific.
7. **Example alignment.** Does the source example actually illustrate this sense? Some
   Tatoeba examples do not (see §5). If not, describe what the example really shows in the
   paraphrase and clarify the register in the definition; do not edit the source sentence.
8. **Paraphrase faithfulness.** It should explain the example in simpler Japanese, not
   repeat it verbatim, not add facts, not translate the English word-for-word.
9. **Notes/xrefs/antonyms.** Translated, coherent, count-matched. The link text itself is
   preserved from Jitendex; translate the gloss after it.
10. **Homographs.** Compare every sequence for the same term/reading; ensure senses are not
    duplicated blindly and the priority/canonical entry is the best one.

## 5. Failure patterns found in the seed build

Real findings from the pilot reviews and fixes. Use these as search patterns.

### Circularity hidden in compounds

- `立てる` → "筋道を考えて、案を**組み立てる**。" (fixed to 案をまとめる)
- `って` → "人が**言っている**ことを、そのまま伝える助詞。" (fixed to 話している)
- `取る` → "意味を**受け取る**" (rewritten to 意味を読み解く)
- `知る` → "**知っている**" forbidden; used 心の中に持っている
- `ない` → "動詞の辞書形に付き…" (wrong; fixed to 未然形)
- `から` in `だからには` (fixed to 前の事情を前提にして…)
- `やる` → `やらない`, `渡る` → `にわたって`, `付ける` → `着ける`

### Kana headwords collide with ordinary grammar

`ない`, `から`, `こと`, `よう`, `たい`, `だけ`, `でも`, `って`, `と`, `に`, `は`, `が`,
`で`, `も`, `な`, `か`, `ね`, `よ`, `さ`, `し`, `て`, `する`, `いる`, `ある`, `なる`,
`くれる`, `もらう`, `あげる`, `おく`, `たつ`, `つく`, `きる`, `ひく`, `ふる` — these
appear inside ordinary words. Agents often rewrote whole sentences to avoid substrings.
Reviewers must check not just exact headword matches but natural-looking compounds.

### Register / dialect errors

- `が` seq 2872273 described as Kyushu; source tag `tsb` is Tosa (Kōchi/Shikoku). Fixed.
- `日(んち)` example ごんち is Hiroshima dialect; definition now says 広島などの方言.
- `だ` mild imperative example 帰るだよ is dialectal/old; definition marks it.
- `ます` was described as respect; it is politeness, not 尊敬語.
- `私` had 14 sequences (わたし, あたし, わたくし, わらわ, わし, あっし, わい, わたい,
  し, わっち, わて, あたい, あて) all defined identically "話し手が自分を指す言葉。";
  fixed with register-specific definitions. Check other homograph families similarly.

### Source example illustrates a different sense

Jitendex inherits Tatoeba examples that do not always match the sense:

- `だ` past/completive auxiliary has a copula example 「３人にはこの食事で十分だ。」
- conjunctive `が` has a subject example 「兄が来て、弟も来た。」
- sentence-final `と` has a full quotative example 「きっと雨が降ると思う。」
- `ます` example 「よろしいですか」 contains no ます.
- `ね` negative suffix has an interjection example 「ねぇ、お願い。」

Fix approach: do not alter the source Japanese sentence. In the definition, describe the
actual grammatical function and flag register; in the paraphrase, describe what the
example really shows. Report the mismatch in the review log.

### Too narrow / too broad / synonym swap

- `人(にん)` counter was "仲間の数" (wrong target; fixed to people in general).
- `です` limited to nouns/na-adjectives; い-adjectives also take です.
- `月` moonlight was vague "夜、空の天体が反射して地上に届く光" (rewritten with sunlight
  reflecting from a body orbiting Earth).
- `大きい → 大い` / `食べる → 食べ物を食べること` prohibited.

### Generic filler and repetition

- `私` ×14 identical definitions (fixed, see above).
- `古い言い方。` appears as a second line in 14 entries. Acceptable as a register note,
  but check whether the first line already carries the meaning; do not use it as the only
  definition.
- `中国語の読みとして使う。` repeated for 10 entries (likely 音読み-only kanji entries);
  review whether it is informative enough.
- `また、その内容。`, `数字の後ろに付けて使う。`, `物の外側の、平らな部分。` repeated 3×.

### Paraphrase failures

- Paraphrase repeats the source sentence (8 `qa_report` flags).
- Paraphrase adds facts not in the example (e.g. バスを使わず; fixed in pilot).
- Paraphrase changes the target particle/word (から → で, その → あの; fixed in pilot).
- Paraphrase explains the function instead of rewording the sentence (fixed in pilot).

### Format / schema issues fixed in the pipeline

- 7.4 MB term bank exceeded Yomitan's 5 MB practical limit → banks now split at 2,500 rows
  **or** 4.5 MB (currently 4 banks).
- `definitionTags` were localized while tag-bank names were not; fixed together.
- `revision` had `+source` and failed Yomitan's numeric revision rule; now `YYYY.MM.DD.N`.
- Dated title `AgentDex [date]` made Yomitan updates unreliable; now stable `AgentDex`.
- `rule` strings: Jitendex's generic `v5` is enough for Yomitan but not DSM's detailed
  deinflector; build emits `v5 v5k`, `vs vs-i`, etc.
- `data` values must be strings; `a href` must be `?query=` or http(s); images must exist
  in the zip; styles.css must be non-empty without `@import`.

## 6. What has been reviewed

| Scope | Entries | Senses | Review | Status |
| --- | ---: | ---: | --- | --- |
| Function words (`generated/batch-001/002`) | 21 | 133 | 11 high, 19 medium, 12 low | fixed (28 high/medium, 12 low) |
| Basic vocabulary (`generated/batch-003/004`) | 40 | 170 | 5 high, 22 medium, 21 low | fixed (28 findings) |
| Everything else | ~2,939 | ~6,965 | **not semantically reviewed** | next priority |

Artifacts: `data/reviews/review-function-words.md`,
`data/reviews/review-basic-vocab.md`, `data/reviews/qa-report-baseline.md`,
`data/reviews/review-pack-sample.md`.

Open `qa_report.py` baseline flags: 14 `new_example_missing_headword` (many likely valid
variants/inflections; inspect), 8 `paraphrase_is_source_sentence`, 0 hard structural errors.

## 7. Review plan for future models

### Phase 1 — cover the core and the risky families first

1. **All 441 core words** (`data/core.json`) not already reviewed. Include every reading
   of homographs. Basic words are hardest to define without circularity and most valuable
   to learners.
2. **Homograph clusters** from `qa_report.py` (バス ×4, パン ×4, あれ ×3, で ×3, タイ ×3,
   は ×2, が ×2, これ ×2, そう ×2, それ ×2, だ ×2, と ×2, どう ×2, ない ×2, ね ×2,
   よる ×2, カラー ×2, ガン ×2, キャリア ×2). Check that senses are distinct and register
   is right; consider cross-linking.
3. **High-polysemy verbs/nouns** (many senses): する, いる, なる, ある, とる, あげる,
   かける, つく, きる, よる, あう, おく, たつ, ひく, ふる, まわす, みる, いう, おもう,
   はなし, はかる, あたる, あがる, さがる, とおす, もつ, でる, はいる, だす, うける, etc.
4. **Random stratified packs** from `tools/review_pack.py` covering nouns, verbs,
   adjectives, adverbs, function words, expressions, other. Aim for 40 entries per pack;
   ~73 packs covers the full 3,000 if every entry gets read once.

### Phase 2 — automated semantic judge + fixer loop

For each pack:

1. Reviewer agent writes `data/reviews/pack-NN-findings.md` with `term#sequence:sense —
   severity — problem — fix`.
2. Fixer agent edits only `data/generated/*.json`, preserving counts.
3. Run `merge → build → validate → validate_yomitan → pytest → qa_report`.
4. Record the pack in `data/reviews/COVERAGE.md` (create it if missing) with entries,
   date, counts, and fixed/skipped findings.
5. Commit.

### Phase 3 — quality improvements beyond fixes

- **Paraphrase audit:** LLM judge compares source Japanese example + English translation +
  generated paraphrase; flag paraphrases that add facts, repeat the sentence, or lose the
  sense. Use the 8 baseline flags as regression tests.
- **Example alignment audit:** flag senses where the source example does not illustrate
  the sense; the reviewer should adjust definition/paraphrase and record the source issue.
- **New-example audit:** verify new `example_ja` sentences are natural, 8–20 characters,
  and use the headword once. Improve `qa_report.py` to include katakana/old readings.
- **Duplicate/homograph merge:** decide policy for same term+reading sequences (merge
  senses, cross-reference, or keep separate). If merging, preserve sequence grouping and
  Yomitan deinflection rules.
- **Tatoeba credits:** download `jpn_sentences_detailed.tsv.bz2`, extract author/license
  for each `source` ID used in examples, write `credits-tatoeba.json`, add
  `source-author`/`source-license` to example `data`, include credits in the zip and
  `NOTICE.md`. Mark CC0 sentences.
- **Coverage expansion:** Jitendex 2026.11.23 has 437,367 rows and 29,695 `★` rows. Extend
  selection (frequency + core), batch, generate with stronger models, merge, validate.
  Keep each release under Yomitan bank limits and re-run schema/validation.
- **Meta banks:** frequency (`term_meta_bank_*`, `frequencyMode: "rank-based"`), pitch
  accent from `term_meta` mode pitch, kanji bank if desired. Add only if they validate
  against Yomitan schemas and do not break DSM import.
- **On-device QA:** import into Yomitan and Droid Sentence Miner, test deinflection, links,
  images, and mining; record screenshots/results in `docs/qa.md`.

## 8. Prompt templates

### Reviewer

```
You are reviewing Japanese definitions for AgentDex, a learner's monolingual dictionary.
Repo: /Users/wilsonneto/www/agentdex
Read STYLE_GUIDE.md, docs/generation-prompt.md, docs/review-handbook.md.
Review <data/reviews/pack-NN.md / listed generated files>. For every sense compare the
generated Japanese with the English source sense in data/batches/*.json.
Check: naturalness; learner level (JLPT N4-N2); sense coverage/order; circularity including
compounds and quoted patterns; register (archaic/dialect/casual/polite/gender); example
actually illustrating the sense; paraphrase faithfulness (no added facts, no source
sentence copy); notes/xrefs/antonyms; whether a learner can act on the definition.
Do not edit generated files.
Write data/reviews/<name>.md:
- one line per finding: term#sequence:sense N — high|medium|low — problem — suggested fix
- summary counts and the five worst entries.
```

### Fixer

```
You are fixing AgentDex findings.
Repo: /Users/wilsonneto/www/agentdex
Read <review report>. Apply all high and medium findings to <generated files>.
Do not change entry/sense counts, sequence, or notes/info/xrefs/antonyms counts.
Do not change the example_ja null-vs-string rule.
Keep defs 1-3 lines, <=60 chars, plain form, Japanese only, no HTML/markdown.
If a source example illustrates another sense/register, explain what it actually shows and
clarify the register in the definition; do not change the source sentence.
Validate JSON and counts; report fixed and skipped findings with reasons.
```

### Generator (new coverage)

```
Write Japanese definitions for AgentDex.
Read STYLE_GUIDE.md and docs/generation-prompt.md; read data/todo/batch-NNN.json;
write data/generated/todo-batch-NNN.json (or retry-batch-NNN.json).
Same entries/sense counts/order; defs 1-3 lines <=60 chars plain form, no circular
headword/reading/variants; notes/info/xrefs/antonyms one Japanese string per source item;
example_ja null iff source has examples, else new 8-20 char sentence; example_paraphrases
one per source example; no English/HTML/markdown; valid UTF-8 JSON. Original wording only.
```

## 9. Commands and files quick reference

```bash
python -m agentdex.fetch_source          # verify/download pinned Jitendex
python -m agentdex.select_words --limit 3000
python -m agentdex.batch                 # full batches from selection
python tools/make_todo.py                # batches for missing sequences
python -m agentdex.generate --workers 4  # OpenAI-compatible API
python -m agentdex.merge                 # generated/*.json → definitions.json
python -m agentdex.build --date 2026-12-14
python -m agentdex.validate dist/agentdex.zip
python tools/validate_yomitan.py dist/agentdex.zip
python tools/qa_report.py --out data/reviews/qa-report.md
python tools/review_pack.py --count 40 --seed 1 --out data/reviews/pack-01.md
pytest
```

Files a reviewer touches:

- read: `data/batches/*.json`, `data/generated/*.json`, `data/selection.json`,
  `STYLE_GUIDE.md`, `docs/generation-prompt.md`
- write: `data/reviews/*.md`; fixers also edit `data/generated/*.json`
- never edit: `dist/*`, `data/definitions.json` (regenerate), `data/source/*`

## 10. Licensing constraints (short form)

- **Jitendex data**: CC BY-SA 4.0, © Stephen Kraus 2023–2026. Jitendex build code is
  AGPL-3.0-or-later; AgentDex does not copy it.
- **JMdict/EDRDG**: CC BY-SA 4.0 plus EDRDG conditions; EDRDG acknowledgement and update
  procedure required. Source is refreshed through the pinned Jitendex release.
- **Tatoeba**: CC BY 2.0 FR; sentence IDs/links preserved; per-sentence author is an open
  gap (see `NOTICE.md`, `docs/licensing.md`).
- **JmdictFurigana**: CC BY-SA; furigana positioning comes through Jitendex.
- **Bundled graphics/HanaMinA**: per-entry `graphic-attribution` preserved; HanaMinA is
  dual-licensed including SIL OFL 1.1; license files are in the zip.
- **Yomitan**: application GPL-3.0; AgentDex only writes its documented file format and
  uses its published JSON schemas as a test oracle (downloaded at validation time, not
  redistributed).
- **No third-party dictionary copying.** Reference sites are for sense coverage only.

## 11. Definition of done for a review round

- [ ] pack reviewed; report saved in `data/reviews/`
- [ ] all high/medium findings applied or explicitly rejected with a reason
- [ ] `pytest` passes
- [ ] `python -m agentdex.validate dist/agentdex.zip` → 0 errors
- [ ] `python tools/validate_yomitan.py dist/agentdex.zip` → 0 errors
- [ ] `python tools/qa_report.py` flags reduced or explained
- [ ] `docs/qa.md` review log updated
- [ ] commit created with a scoped message
