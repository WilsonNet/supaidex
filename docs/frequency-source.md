# Frequency source

`data/frequency.json` ranks 10,000 Japanese headwords for deciding which entries to write
first. It is a **derived ranking**, not a copy of any corpus. The raw corpora are not
committed.

## Chosen sources

| Role | Source | Version / date | License |
| --- | --- | --- | --- |
| Frequency (main) | Japanese Wikipedia XML dump, chunk 4 | `jawiki-20261201-pages-articles-multistream4.xml-p902408p1721646.bz2`, dump dated 2026-12-01; downloaded 2026-12-14 | CC BY-SA 4.0 |
| Frequency (conversational adjustment) | Tatoeba Japanese sentence export | `jpn_sentences.tsv.bz2`, downloaded 2026-12-14; no dated version in the export | CC BY 2.0 FR |
| Reading / entry validation | JMdict via jmdict-simplified | 3.6.2, `dictDate` 2026-12-07 (release `3.6.2+20261208010459`) | CC BY-SA 4.0 (EDRDG) |
| Tokenizer | MeCab + IPADIC | MeCab 0.996, IPADIC 2.7.0-20070801 | tools only, not redistributed |

URLs:

- https://dumps.wikimedia.org/jawiki/20261201/jawiki-20261201-pages-articles-multistream4.xml-p902408p1721646.bz2
  (the same file was also served under `jawiki/latest/` at download time)
- https://downloads.tatoeba.org/exports/per_language/jpn/jpn_sentences.tsv.bz2
- https://github.com/scriptin/jmdict-simplified/releases/tag/3.6.2%2B20261208010459
- https://tatoeba.org/en/terms_of_use
- https://foundation.wikimedia.org/wiki/Policy:Terms_of_Use
- https://www.edrdg.org/edrdg/licence.html

Corpus sizes actually processed:

- Wikipedia: 234,009 namespace-0, non-redirect articles with colon-free titles from the
  chunk; 177,721,543 characters of cleaned text; 98,628,592 MeCab morphemes.
- Tatoeba: 249,020 Japanese sentences; 2,844,923 MeCab morphemes.

## License and attribution

### Wikipedia

Japanese Wikipedia text is licensed **CC BY-SA 4.0**. Reuse requires attribution to
Wikipedia contributors, a link to the license, an indication of changes, and distribution
of adapted material under CC BY-SA 4.0 (or a compatible license).

### Tatoeba

Tatoeba sentences are licensed **CC BY 2.0 FR**. Reuse requires attribution to Tatoeba and
its contributors. There is no share-alike clause.

### JMdict

JMdict is licensed **CC BY-SA 4.0** by the Electronic Dictionary Research and Development
Group (EDRDG). Only readings and entry existence were taken from it, but the output is
still a derivative, so the attribution stays.

### The derived file

Because it adapts Wikipedia text, `data/frequency.json` is distributed under
**CC BY-SA 4.0**, which is the same license already used for AgentDex data
(`LICENSE-DATA`). Redistribution of this derived ranking is allowed, including commercial
use, provided that:

1. Wikipedia contributors, Tatoeba contributors, and EDRDG/JMdict are credited.
2. The CC BY-SA 4.0 and CC BY 2.0 FR licenses are linked.
3. The changes are stated.
4. The ranking (and anything built from it) stays under CC BY-SA 4.0.

No source used here has a NonCommercial or NoDerivatives clause.

Attribution text to ship with the data:

> Frequency ranking derived from Japanese Wikipedia (Wikipedia contributors, CC BY-SA 4.0)
> and Tatoeba Japanese sentences (Tatoeba contributors, CC BY 2.0 FR). Readings normalized
> against JMdict (Electronic Dictionary Research and Development Group, CC BY-SA 4.0).
> Changes: extraction, tokenization, lemmatization, filtering, score combination, variant
> merging, and selection of the top 10,000 headwords.

## Why this source

- **Clear licenses.** Wikipedia and Tatoeba state their terms explicitly. Neither adds a
  NonCommercial restriction.
- **Japanese tokenization in context.** MeCab with IPADIC is run on sentences, not on
  isolated tokens. This produces dictionary lemmas (`食べる`, `行く`, `見る`, `言う`) and
  readings instead of subtitle fragments such as `食べ`, `行っ`, `見`, `言い`.
- **Kana-only words survive.** `する`, `いる`, `ある`, `こと`, `もの`, `ため` rank high,
  while particles, auxiliaries, suffixes, numerals, and person names are filtered out.
- **No API keys and no giant corpus in the repository.** Only the derived top-10k file is
  committed.

## Candidates evaluated and rejected

### `hermitdave/FrequencyWords` Japanese list

File: https://raw.githubusercontent.com/hermitdave/FrequencyWords/master/content/2018/ja/ja_full.txt
(34,504 lines), derived from OpenSubtitles 2018.

- Repository license: MIT for code; the README says CC BY-SA 4.0 for content
  (https://github.com/hermitdave/FrequencyWords).
- Upstream problem: OPUS and the University of Helsinki catalogue describe the
  OpenSubtitles collection as **CC BY-NC 4.0**
  (https://datakatalogi.helsinki.fi/items/a610ccf1-8222-4217-9bad-e98570402383/full).
  A downstream repository cannot relicense NonCommercial source material as CC BY-SA.
- Data quality: the Japanese list is raw subtitle tokenization. It contains punctuation
  (`、`, `。`, `」`, `（`), verb stems (`言`, `行`, `知`, `分か`), and no lemmas or readings.
  Re-tokenizing it would discard most of its value.

Rejected: license conflict plus unusable Japanese morphology.

### `rspeer/wordfreq`

Version 3.1.1. The package works on Python 3.15, and `large_ja.msgpack.gz` contains
214,960 Japanese surface tokens.

- Package code: Apache 2.0. Data: CC BY-SA 4.0, explicitly stated in
  https://github.com/rspeer/wordfreq/blob/master/NOTICE.md.
- Problem: the Japanese data is an aggregate that includes OpenSubtitles 2018 alongside
  Wikipedia, OSCAR, Twitter, and Reddit. The same OpenSubtitles uncertainty applies, and
  the per-source breakdown is not shipped in a form that lets us exclude it cleanly.
- A practical problem found while testing: parsing the shipped surface tokens in isolation
  produces artifacts (`出` as a person name, `者` read `もの`, `てる` from `照る`). A
  context-sensitive corpus build is more reliable.

Rejected: aggregated upstream licensing is less clear than building from Wikipedia and
Tatoeba directly.

### `IlyaSemenov/wikipedia-word-frequency`, `jawiki-2022-08-29.txt`

A pre-generated Wikipedia word list (1,709,624 lines, 37.7 MB):
https://github.com/IlyaSemenov/wikipedia-word-frequency/blob/master/results/jawiki-2022-08-29.txt.
The repository is MIT, and the data comes from Wikipedia.

- Problem: the generator is whitespace-based. Japanese is not segmented, so the output is a
  mixture of headings and unsegmented phrases, plus HTML/English artifacts (`the`, `of`,
  `amp`, `gt`, `lt`). It is not a headword list.

Rejected: unusable for Japanese without re-tokenizing the original dump anyway.

### JPDB / BCCWJ

Not used. Excluded by the task and by their terms.

## Method

### 1. Wikipedia extraction

- Streamed the bzip2 XML chunk with `xml.etree.ElementTree.iterparse`.
- Kept pages with namespace `0`, no `<redirect>`, and no colon in the title.
- Extracted the revision text.
- Did not use the abstract dump (no longer published) or the full 4.8 GB dump. Chunk 4 is
  a contiguous page-ID slice (902408–1721646) of the 2026-12-01 `jawiki` dump.

### 2. Wikitext cleaning and normalization

Applied in this order:

1. Remove HTML comments, `<ref>` blocks, tables, and templates (four nested passes).
2. Remove file/category links and external-link markup; keep link labels.
3. Remove HTML tags, headings, list markers, and table rows.
4. Remove parenthesized biographical blocks that contain a four-digit year (these are name
   readings and birth/death data, not prose).
5. Remove date expressions (`2026年`, `5月`, `18日`, era years, and combinations). Without
   this step `月` ranked third because Wikipedia is full of dates; the same applied to `日`
   and `年`.
6. HTML-unescape and apply **NFKC**.
7. Drop lines where more than 15% of characters are digits.
8. Keep only lines containing at least one Japanese character, and split long paragraphs at
   sentence boundaries (≤700 characters per MeCab input line).

### 3. Tokenization

- MeCab 0.996 with IPADIC 2.7.0-20070801, output format `-Ochasen`.
- Each cleaned line is parsed with sentence context, giving surface form, katakana reading,
  lemma, and POS.
- The same pipeline is run over the Tatoeba sentences.

### 4. Filtering

Dropped from the counts:

- Particles (`助詞`), auxiliaries (`助動詞`), symbols (`記号`), fillers. These are
  grammar, not vocabulary; leaving them in would fill the top of the list with `の`, `に`,
  `は`, `た`, `て` and crowd out content words. They can be added to the dictionary from
  grammar tables independently of this ranking.
- Prefixes and suffixes (`接頭詞`, `名詞-接尾`, `動詞-接尾`, `形容詞-接尾`).
- Numerals (`名詞-数`) and person names (`名詞-固有名詞-人名`).
- Single-kana lemmas; lemmas longer than 24 characters; lemmas with no Japanese character.
- Bound/contracted forms that the tokenizer produces from names or casual speech:
  `おる`, `てる`, `ちゃう`, `じゃう`, `せる`, `させる`, `れる`, `られる`. In particular,
  `おる` was polluted by names ending in *-tōru* / *-kaoru*.

Kept on purpose: `名詞-非自立` (`こと`, `もの`, `ため`, `よう`), conjunctions (`でも`,
`しかし`), interjections (`あっ`, `ありがとう`), and all content-word POS classes. This is
why common kana-only words rank normally while `なっ`, `まし`, `れ`, `だっ` do not appear.

### 5. Combining Wikipedia and Tatoeba

For each lemma:

```
p = count_wiki / 98,628,592 + 0.03 * count_tatoeba / 2,844,923
```

The denominator is the total number of morphemes, including filtered ones, so `p` is a
per-token probability.

The Tatoeba weight (`0.03`) is deliberately small. Tatoeba is 35× smaller than the
Wikipedia sample and is dialogue-heavy, so it over-represents first- and second-person
pronouns (`私` is 1.18% of its morphemes). The small weight lets everyday conversational
words such as `食べる`, `猫`, and `歩く` move up without letting the pronoun distribution
dominate the top of the list.

### 6. Score

```
score = 9 + log10(p)
```

This is a zipf-like scale: each +1.0 is a 10× increase in per-token probability. Scores are
rounded to four decimals. Higher is more frequent. Scores are only comparable inside this
file.

### 7. Readings

- If the lemma is a JMdict form, use the kana reading of the matching JMdict entry.
  Entry selection prefers a POS match with the dominant MeCab POS, then a form marked
  common, then the lower JMdict ID.
- The most frequent corpus reading is used to choose between readings when a lemma has
  several.
- Fallback: the MeCab reading converted from katakana to hiragana.
- Kana-only terms get `reading = term`.
- A final check drops any row whose reading still contains a kanji (14 rows in the
  10k window).

### 8. Kanji/kana variant merging

Japanese corpora write the same word in different scripts. For each kana lemma, the builder
looks for a JMdict entry that also contains a kanji lemma present in the ranking. It merges
the two when the kanji form's probability is at least 20% of the kana form's probability.

Examples:

- `いう` + `言う` → `言う` (kanji wins).
- `くる` + `来る` → `来る` (kanji wins).
- `みる` + `見る` → `見る`.
- `こと` + `事` → `こと` (kana is much more frequent).
- `もの` + `物` / `者` → `もの`.
- `ため` + `為` → `ため`.

After merging, rows are deduplicated by `term`. A term with several readings keeps the
highest-scoring entry only.

### 9. JMdict membership and final selection

- Every surviving term must be a surface form in JMdict (`kanji` or `kana`). This makes the
  file directly usable for an AgentDex/JMdict-derived dictionary; corpus tokens that are
  not dictionary entries are discarded.
- Drop mixed-script terms (for example full-width digit forms such as `１つ`).
- Sort by `p` descending, take 10,000, assign `rank` 1..10000.

No rank was edited by hand after the build.

## Sanity check

Values read from the committed file:

| Word | Rank | Score | Reading |
| --- | ---: | ---: | --- |
| 私 | 50 | 5.6564 | わたし |
| 人 | 116 | 5.4571 | ひと |
| 時間 | 181 | 5.3557 | じかん |
| 日本 | 9 | 6.1966 | にほん |
| 食べる | 729 | 4.9353 | たべる |
| 行く | 35 | 5.7541 | いく |
| 見る | 34 | 5.7566 | みる |
| 言う | 16 | 5.9523 | いう |
| 多い | 41 | 5.7248 | おおい |
| 学校 | 46 | 5.6826 | がっこう |
| 猫 | 1718 | 4.6162 | ねこ |
| 歩く | 2084 | 4.5315 | あるく |

All twelve words are present. Notes on the less obvious positions:

- **日本 at 9** is expected: Wikipedia is encyclopedic and `日本` appears in titles, lead
  paragraphs, and article prose constantly. It is a valid headword, but its rank is
  corpus-specific.
- **私 at 50, above 人 at 116.** Wikipedia alone has `人` about twice as often as `私`
  (22,442 vs 9,872), but Tatoeba has `私` about six times as often as `人` (33,500 vs
  5,588). The small Tatoeba weight lifts `私`. In addition, `人` is undercounted because
  compounds such as `日本人`, `三人`, and `人口` are single MeCab tokens, so they do not
  count toward the standalone `人` lemma. The inversion is a known limitation of lemma
  counting, not a missing entry.
- **食べる at 729.** Formal Wikipedia prose uses `食べる` less than conversational corpora
  do. Tatoeba adds only 2,876 occurrences, so it stays below encyclopedic nouns. This is
  still a normal rank for a written corpus and not an error.
- **猫 at 1718 and 歩く at 2084.** Wikipedia mentions cats and walking less than news,
  blogs, or subtitles do. Both are comfortably inside the top 2,100, which is enough for
  inclusion ordering.

No word needed a manual rank fix.

## Known biases and limitations

- **Encyclopedic register.** Wikipedia favours formal written Japanese: `現在`, `時代`,
  `作品`, `放送`, `使用`, `活動`, `研究`, `出身`, `選手`, `番組`, `大会`, `試合`, `優勝`
  rank higher than they would in conversation. Slang, internet vocabulary, and casual
  contractions are underrepresented.
- **Proper nouns.** 701 of the 10,000 entries (7.0%) are `名詞-固有名詞`. Most are useful
  (`日本`, `東京`, `アメリカ`, `大阪`, `京都`), but the tail also contains places,
  companies, and historical figures that are not core vocabulary. The project can filter
  these later if desired; the ranking does not hide them.
- **Dialogue bias from Tatoeba.** Pronouns (`私`, `彼`, `彼女`, `あなた`) are boosted even at
  the reduced weight. `彼` is rank 19. Treat the top 100 as "common in the mixed corpus",
  not as a claim about written Japanese only.
- **Compound undercounting.** MeCab treats `日本人`, `三人`, `人口`, `来年`, and similar
  compounds as one token. Words that mostly appear inside compounds (`人`, `年`, `月`, `日`)
  get less standalone credit than a word-level corpus would give them.
- **Chunk, not the whole Wikipedia.** The build used one 234k-article chunk (page IDs
  902408–1721646), not all 1.4M Japanese Wikipedia articles. The slice is contiguous by
  page ID, so articles created in a similar period are over-represented relative to a
  random sample. Frequencies for very common words are stable; ranks beyond roughly 5,000
  are noisy.
- **Tokenizer age.** IPADIC is from 2007. New words, recent katakana loans, and many proper
  names are missing or misparsed. The stoplist removes the worst artifacts, but it cannot
  recover words the dictionary does not know.
- **Readings are corpus readings.** For homographs the chosen reading is the dominant one
  for the selected JMdict entry. Some headwords show a secondary reading (`日` = `にち`,
  `間` = `ま`, `後` = `のち`). This does not affect the rank, but do not treat these
  readings as a statement that the secondary reading is the most common one.
- **Date removal.** Removing dates fixed gross inflation of `月`/`日`/`年`, but it also
  removes legitimate uses of those words in dates. Their remaining counts reflect
  non-date prose (moon, day, year as concepts).
- **No smoothing.** The file is a raw corpus ranking. Low-frequency entries near rank
  10,000 have fewer than about 500 Wikipedia occurrences and can move substantially with a
  different dump.

## Reproducibility

- Tools: Python 3.15, MeCab 0.996 (`/opt/homebrew/bin/mecab`), IPADIC 2.7.0-20070801,
  jmdict-simplified 3.6.2.
- The build scripts were throwaway copies under `/tmp`; the algorithm is fully described
  above. No API keys were used.
- Raw corpora are not committed. The only artifact this frequency build adds to the
  repository is `data/frequency.json`.
- `agentdex/select_words.py` reads this file: it accepts the top-level array and matches
  on `term` and `reading` using `rank`.
- Validation performed on the committed file: 10,000 rows, ranks exactly 1..10000,
  non-increasing scores, unique terms, all terms Japanese-script only, no kanji in
  readings, valid UTF-8 JSON.

## File schema

```json
[
  {"term": "する", "reading": "する", "rank": 1, "score": 7.4938, "source": "jawiki+tatoeba"}
]
```

- `term`: dictionary-style surface form. Kanji is preferred when the kanji form carries at
  least 20% of the word's corpus probability; otherwise the kana form is kept.
- `reading`: hiragana (katakana for loanwords written in katakana).
- `rank`: 1 = most frequent.
- `score`: `9 + log10(p)` where `p` is the combined per-morpheme probability.
- `source`: `jawiki+tatoeba` for every row in this build.
