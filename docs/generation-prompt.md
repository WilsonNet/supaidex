# Generation contract

Read [`STYLE_GUIDE.md`](../STYLE_GUIDE.md) first. This file is the exact input/output
format for one **seed** batch (`data/batches/batch-NNN.json` →
`data/generated/<batch>.json`). Follow it literally; `supaidex.merge` rejects deviations.
The full Jitendex port uses its own compact Tier A/Tier B contract and REST transport in
[`full-port.md`](full-port.md); it does not invent examples for source-less senses.

## Input

One file from `data/batches/batch-NNN.json`:

```json
{
  "batch": "batch-001",
  "source": {"title": "Jitendex.org [2026-11-23]", "revision": "2026.11.23.0"},
  "entries": [
    {
      "sequence": 1514320,
      "term": "歩く",
      "reading": "あるく",
      "variants": ["歩く（あるく）"],
      "senses": [
        {
          "pos": ["v5k", "vi"],
          "defs": ["to walk"],
          "notes": [],
          "examples": [
            {"ja": "歩いて行きますか？それともバスで行きますか？", "en": "Will you go on foot or by bus?"}
          ],
          "info": [],
          "xrefs": [],
          "antonyms": []
        }
      ]
    }
  ]
}
```

- Every entry is one Jitendex sequence. `senses` is the complete sense list, in order.
- `defs` are English source glosses. They are **source material only**; the built
  dictionary never contains them.
- `examples[].ja` is an authentic Tatoeba sentence. Keep it. `examples[].en` is its English
  translation; replace it with a Japanese paraphrase in the output.
- `info` are extra English explanation glosses (Explanation / Literally / Figuratively).
- `xrefs` / `antonyms` are English glosses attached to links. Link text is Japanese; do not
  output the link itself.

## Output

Write one file to `data/generated/<batch>.json`. Same `batch` name, same entry count, same
sense count and order:

```json
{
  "batch": "batch-001",
  "entries": [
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
  ]
}
```

### Field rules

| Field | Rule |
| --- | --- |
| `sequence` | integer, copied from the input entry |
| `term` | copied exactly |
| `defs` | 1–3 strings, Japanese, plain form, ≤60 characters each, no circular definition |
| `notes` | one Japanese string per input `notes` entry; `[]` if none |
| `example_ja` | `null` when the source has examples; a new 8–20 character Japanese sentence when it has none |
| `example_paraphrases` | one Japanese string per source example, or exactly one for a new example; each ≤60 characters |
| `info` | one Japanese string per input `info` entry; `[]` if none |
| `xrefs` | one Japanese gloss per input `xrefs` entry; `[]` if none |
| `antonyms` | one Japanese gloss per input `antonyms` entry; `[]` if none |

- Never change the number of senses.
- Never change the number of notes, examples, info glosses, xrefs, or antonyms.
- When the source has no example, `example_ja` must be a new sentence and
  `example_paraphrases` must have exactly one line.
- `example_paraphrases` must start with a simple Japanese rewording, not a translation of
  the English. The build adds the `言い換え：` prefix itself; do not include it.
- Write plain Japanese strings only: no HTML, no markdown, no ruby, no `「」` around the
  whole definition, no JSON inside a string.
- The output must be valid UTF-8 JSON with a top-level object. No code fences, no comments,
  no trailing commas.

## Quality rules that matter most

1. **No circular definitions.** The headword, reading, and all variants must not appear in
   the definition. For 歩く, do not write 歩く or あるく.
2. **Learner vocabulary.** JLPT N5–N3 words, common kanji, short sentences. If you need a
   rare word, explain it in simpler words.
3. **Concrete.** Describe the action, object, situation, or function. Do not answer with a
   synonym (大きい → 大い is wrong).
4. **Cover every sense.** Do not merge, reorder, add, or drop senses.
5. **Function words** (particles, auxiliaries, conjunctions, counters): describe the
   grammatical function and give a short pattern in the definition. Example:
   「文の主題を示す助詞。「私は学生です」のように使う。」
6. **Basic verbs** (する, ある, いる, なる, 行く, 来る, 見る, 取る, かける, あげる,
   もらう, くれる): describe the typical action and the typical object/partner. Do not
   define them with a rarer synonym.
7. **Polysemy** (かける, とる, つく, きる, よる, あう): give one concrete paraphrase per
   Jitendex sense. Use the source sense order.
8. **No copying.** Do not copy Weblio, goo辞書, コトバンク, 大辞泉, 大辞林, 新明解,
   三省堂, Wiktionary, or any other dictionary. Write original wording.
9. **No English.** Except established acronyms (IT, OK, TV, DNA) and proper nouns that are
   already in the source example. Notes, glosses, and paraphrases must be Japanese.
10. **Neutral tone.** No opinions, no encyclopedic trivia, no slurs. For sensitive words, be
    factual and add a short usage note if the source has one.

## Self-check before writing

- [ ] entry count matches the input
- [ ] every sense count matches the input
- [ ] every `notes`/`info`/`xrefs`/`antonyms`/`example_paraphrases` count matches
- [ ] no headword or reading appears in its own `defs`
- [ ] every `defs` line is ≤60 characters and 1–3 lines
- [ ] every `example_ja` is null exactly when the source had examples
- [ ] every new example is a natural sentence that uses the headword
- [ ] no English left in any output string
- [ ] valid JSON, UTF-8, no code fences

## Batch-specific notes

- **Particles and grammar** (は, が, を, に, で, と, も, の, から, まで, だ, です, ます,
  ない): define the function, not a translation. Use one short pattern. Keep the
  definition under 60 characters.
- **Counters and numbers**: say what is counted and give the pattern 「〜個」「〜人」.
- **Demonstratives and pronouns**: explain the pointing function (near/far, speaker/listener).
- **Conjunctions**: explain what the two clauses do (reason, contrast, addition, sequence).
- **Welcome/idiomatic expressions**: explain when the phrase is said.
- **Names and places**: define as 「〜の名前」「〜にある場所」, not with trivia.
- **Sensitive/anatomical words**: neutral, factual, no slang unless the source marks it as
  slang; keep the source register note.

## Worked examples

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
    },
    {
      "defs": ["あちこちを回って歩く。"],
      "notes": [],
      "example_ja": "毎朝、公園を歩く。",
      "example_paraphrases": ["毎朝、公園を歩いて回る。"],
      "info": [],
      "xrefs": [],
      "antonyms": []
    }
  ]
}
```

```json
{
  "sequence": 1000000,
  "term": "は",
  "senses": [
    {
      "defs": ["文の主題を示す助詞。「私は学生です」のように使う。"],
      "notes": [],
      "example_ja": null,
      "example_paraphrases": ["私は学生です、という文で主題を表す。"],
      "info": [],
      "xrefs": [],
      "antonyms": []
    }
  ]
}
```

The `は` example is illustrative; follow the actual source sense count.
