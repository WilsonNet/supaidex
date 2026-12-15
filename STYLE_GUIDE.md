# AgentDex style guide

AgentDex is a **monolingual learner's dictionary**. The reader is studying Japanese at
roughly JLPT N4–N2 and can already read kana and common kanji. Every definition must be
understandable without a second dictionary.

This guide is normative for AI generation, human editing, and review.

## 1. Voice and grammar

- Use the **plain form** (だ・である体). Do not use です・ます in definitions.
- One sentence per definition line. Keep a line under **40 Japanese characters** when
  possible; hard limit 60.
- Use **at most three definition lines per sense**. A fourth line usually means the sense
  should be split or the wording is too vague.
- Prefer active voice and concrete subjects. Avoid passive chains and double negatives.
- Do not use あなた. Use 人, 相手, 読者, or a concrete noun.
- Do not use rhetorical questions.
- End noun definitions with こと／もの／人／所／言葉／状態 etc. rather than leaving a bare noun.
- End verb definitions with a verb in the dictionary form (…する, …進む, …変わる).
- End adjective definitions with …状態だ, …と感じる, …という意味だ.

## 2. Vocabulary

- Prefer **JLPT N5–N3** words. If a N1/N0 word is unavoidable, explain it in the same line
  with simpler words.
- Prefer **common kanji**. Write rare kanji in kana.
- Avoid 四字熟語, 古語, 専門用語, 業界用語, and literary expressions unless the headword is one.
- Avoid synonyms that are rarer than the headword. A definition that sends the learner to
  another rare word has failed.
- Use one term for one concept across the whole dictionary (for example always 自動詞,
  never 自動動詞).
- Do not use English words except established acronyms (IT, OK, DNA) and proper nouns.

## 3. No circular definitions

**Never use the headword, its reading, or an inflected form of it inside its own
definition.** This is the single most common failure of monolingual dictionaries.

Bad (circular):

- 歩く → 歩くこと。
- 猫 → 猫という動物。
- 食べる → 食べ物を食べること。

Good:

- 歩く → 足を交互に動かして、地面を進む。
- 猫 → 小さな家畜。人と暮らし、よく鳴く。ねずみを捕ることもある。
- 食べる → 食物を口に入れ、かんで飲み込む。

For function words and grammar items, describe the function instead of paraphrasing the
word:

- は → 文の主題を示す助詞。「私は学生です」のように使う。
- する → 動作を表す名詞に付いて、その動作を行う意を表す。
- ので → 理由や原因を表す接続助詞。「雨なので行かない」のように使う。

If the headword is a single kana (は, を, に), quoting it in 「」 inside an example is
allowed once; the validator treats quoted occurrences as examples, not circular
definitions. Do not otherwise repeat it.

## 4. Sense coverage

- Jitendex senses are the source of truth. Produce **one output sense per source sense**,
  in the same order. Never merge, reorder, add, or drop senses.
- If one source sense bundles clearly different meanings, keep it as one sense but give
  up to three definition lines that separate them.
- Put the most common meaning first (Jitendex already orders senses).
- Do not invent a sense that is not in the source.
- For archaic, rare, dialect, or specialized senses, keep the sense and add a short note
  (「古い言い方」「関西地方の言い方」「医学の用語」など).

## 5. Definitions by part of speech

| Type | Pattern | Example |
| --- | --- | --- |
| Noun (concrete) | …のこと。…するもの。…の人。 | 学校 → 先生と生徒が集まり、勉強や教養を学ぶ所。 |
| Noun (abstract) | …という考え。…という状態。 | 自由 → 自分で決め、行動できる状態。 |
| Verb | …する。…の状態になる。 | 走る → 足を速く動かして進む。 |
| い-adjective | …という状態だ。…と感じる。 | 暑い → 気温が高くて、体が熱く感じる状態だ。 |
| な-adjective | …という性質だ。…な様子だ。 | 静か → 音が小さく、落ち着いている様子だ。 |
| Adverb | …する様子。…という程度。 | ゆっくり → 動作の速さが遅い様子。 |
| Particle | …を表す助詞。…のように使う。 | が → 動作をする人や物を示す助詞。 |
| Counter | …を数える言葉。 | 冊 → 本やノートを数える言葉。 |
| Interjection | …のときに言う言葉。 | もしもし → 電話で相手に呼びかけるときに言う言葉。 |
| Conjunction | …をつなぐ言葉。 | しかし → 前の内容と反対の内容をつなぐ言葉。 |
| Pronoun | …を指す言葉。 | 私 → 話し手が自分を指す言葉。 |
| Proper noun | …の名前。…にある場所。 | 日本 → アジアの東にある国。 |

## 6. Basic and "hard" words

Basic words are hard because their meaning is obvious to natives. Do not answer with a
synonym. Describe the **typical action, object, situation, or function**.

- いい → 望ましい状態だ。問題がなく、満足できる。
- ある（存在） → 物や人が存在する。
- いる（存在） → 人や動物がそこに存在する。
- 見る → 目でとらえる。意識して視線を向ける。
- 聞く → 耳で音や話を受け取る。また、人に質問する。
- 上げる → 低い所から高い所へ移す。
- もらう → 人から物や行為を受ける。
- かける → 上に置く／電話をする／時間や金を使う、など多くの意味に分かれる。Jitendex の
  感覚ごとに具体的な目的語を示す。

For very broad verbs such as かける, とる, あう, give **one concrete paraphrase per
Jitendex sense**, not a vague umbrella definition.

## 7. Example sentences

Jitendex examples come from Tatoeba. Keep the Japanese sentence exactly as it is (ruby,
keyword highlight, and punctuation included). Do not edit the Japanese example.

The English translation line becomes a **simple Japanese paraphrase**:

- Rewrite the meaning in easier Japanese; do not translate word for word.
- Keep it under 60 characters.
- Keep the key word's meaning in the example clear.
- If the example is too literary or ambiguous, the paraphrase may explain the situation:
  「店で店員に声をかける場面。」
- Do not add new facts that are not in the example.

For a sense with **no** Tatoeba example, write one new example sentence:

- 8–20 characters, one clause, natural and common.
- Use the headword in its most typical form.
- Do not use the headword twice.
- Add a simple paraphrase.
- Avoid names, brand names, and culture-specific references.

## 8. Notes, cross-references, antonyms

- **Sense notes**: translate the English note into short Japanese. Explain register,
  orthography, dialect, or usage. Example: 「also written 良い」 → 「「良い」とも書く。」
- **Cross-references**: keep the link and its Japanese link text. Translate only the
  English explanation after it. Label 「参照」.
- **Antonyms**: keep the link. Translate the English gloss. Label 「対義語」.
- **Part-of-speech labels**: use the standard Japanese names from
  `agentdex/tags_ja.py` (名詞, 五段動詞, 一段動詞, い形容詞, な形容詞, 副詞, 助詞, 助動詞,
  接続詞, 感動詞, 連体詞, 接頭辞, 接尾辞, 他動詞, 自動詞, サ変名詞, …).
- **Form/priority tags**: keep Jitendex's markers and localize the label:
  ★ → ★, priority form → 優先表記, rarely used form → まれな表記,
  old kanji form → 旧字体, obsolete reading → 古い読み, irregular form → 不規則な表記,
  ateji form → 当て字, special reading → 熟字訓.

## 9. Style and punctuation

- Use full stops 。 at the end of every definition line.
- Use Japanese commas 、 and full stops 。. No half-width , or .
- Use 「」 for quoted words and examples.
- Use ・ for lists inside a line, not bullet characters.
- Do not use emoji, markdown, or HTML in the generated text.
- Write numbers with Arabic digits (3, 10) unless the word itself is a counter.
- Keep the same wording for repeated concepts.

## 10. Prohibited

- Copying sentences from Weblio, goo辞書, コトバンク, 大辞泉, 大辞林, 新明解, 三省堂,
  Wiktionary, or any other dictionary, even with minor edits.
- Machine-translating an English gloss word for word.
- Adding encyclopedic detail (history, taxonomy, trivia) that a learner does not need.
- Adding opinions, evaluations, or examples about real people.
- Slurs, derogatory language, or unnecessary sexual/medical detail. For sensitive words,
  be neutral and factual, and add a usage note.
- Leaving English text in a definition, note, paraphrase, or gloss.
- Using the headword inside its own definition.
- Adding or removing senses.

## 11. Output contract

Generation output is one JSON object per batch, with one object per entry:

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

- `sequence` must match the batch entry; `term` is copied.
- `senses` must have exactly the same length and order as the source entry.
- `defs`: 1–3 strings.
- `notes`, `info`, `xrefs`, `antonyms`: one Japanese string per source box, in source
  order; `[]` when the source has none.
- `example_ja`: `null` when the source already has examples; a new sentence when it does
  not.
- `example_paraphrases`: one Japanese line per source example, or exactly one for a new
  example. The build adds the `言い換え：` prefix itself.

This seed output contract requires a generated example for every source-less sense. The
full port uses compact Tier A/B schemas and does **not** invent examples: source-less
senses have no example box (see [`docs/full-port.md`](docs/full-port.md)). Both modes
share the style rules and count-preservation rules above.

See [`docs/generation-prompt.md`](docs/generation-prompt.md) for the full seed contract and
[`docs/pipeline.md`](docs/pipeline.md) for the pipeline.
