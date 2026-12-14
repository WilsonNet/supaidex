# Jitendex structured-content map

Machine-actionable map of every node shape in Jitendex's Yomitan `glossary`, so a transformer can
walk the tree and replace English text without breaking structure.

* **Source**: `jitendex.org` Yomitan release, `index.json` title `"Jitendex.org [2026-11-23]"`,
  revision `2026.11.23.0`, format 3, `sourceLanguage: ja`, `targetLanguage: en`.
* **Extracted at**: `/tmp/agentdex-src/jx` — `index.json`, `styles.css`, `tag_bank_1.json`,
  `term_bank_1.json` … `term_bank_219.json`.
* **Volume**: 219 banks, **437,367 term rows** (218 banks of 2,000 rows + `term_bank_219` with 1,367).
* **Method**: every bank parsed and every node visited (`/tmp` throwaway scripts). All counts in this
  document are **full-file counts**, not estimates; nothing was sampled except the explicitly marked
  `sample` tables (stride 80, 5,468 rows, all 219 banks). No claim here is inferred — each shape below
  was found in the data, and each JSON snippet is copied verbatim from a named row.
* **Companion data**: [`../data/jitendex-inventory.json`](../data/jitendex-inventory.json)
  (all counters + canonical snippets) and [`../data/tag-codes.json`](../data/tag-codes.json)
  (226 tag codes → English label, tooltip, count).
* **Format contract**: [`yomitan-format.md`](yomitan-format.md) §4 states what the Yomitan and DSM
  importers accept and render. This document states what Jitendex actually contains. Where they
  differ, this one wins: it is measured, not specified.

---

## 1. The row envelope

A term bank is a JSON array of rows. Each row is 8 elements:

```
[term, reading, definitionTags, rules, score, glossary, sequence, termTags]
```

| index | field | content | touched by a port? |
| ---: | --- | --- | --- |
| 0 | `term` | headword as displayed (`歩く`) | no |
| 1 | `reading` | kana reading (`あるく`) | no |
| 2 | `definitionTags` | priority tags, **non-breaking space** (U+00A0) separated: `""` 277,541, `old\u00a0kanji\u00a0form` 119,786, `★` 21,950, `★ priority\u00a0form` 7,552, `rarely\u00a0used\u00a0form` 5,957, … 22 distinct values | no (display strings, but they are *tags*, not glossary HTML) |
| 3 | `rules` | deinflection rules, 9 distinct values: `""` 400,278, `v5` 20,500, `v1` 9,521, `adj-i` 5,742, `vs` 996, `vk` 184, `vz` 128, `v5 vs` 17, `v5-s` 1 | **never** — Yomitan needs these to find the row |
| 4 | `score` | always an `int` (`200`, `-101`, `0`) | no |
| 5 | `glossary` | array of 1 or 2 entries — **the only HTML-bearing field** | yes |
| 6 | `sequence` | JMdict sequence id (negative for redirect rows, e.g. `-1000130`) | no |
| 7 | `termTags` | always `""` in this release | no |

### `glossary` array

| shape | count |
| --- | ---: |
| `[ {structured-content} ]` | 298,865 |
| `[ {structured-content}, [ … ] ]` | 138,502 |

Element 0 is **always** `{"type": "structured-content", "content": …}`. Its `content` is a list for
297,779 rows and a single object for 139,588 rows (all of them redirects — see §5.1).

Element 1, when present, is **not** a node: it is Yomitan's bare structured-content form, always
`[<headword>, ["redirected from <term>"]]`:

```json
["Ｎ響", ["redirected from Ｎ響"]]
```

The two "響" glyphs are different code points: the first is U+97FF, the payload uses the
compatibility ideograph U+FA69. They look identical, so compare byte-wise, never by eye.

Both strings are Japanese/header text — keep verbatim. 1,086 redirects have no such payload.

---

## 2. Top-level shapes

Only **five** sequences occur at the top level of `structured-content.content`. `attribution`, when
present, is always the **last** child.

| # | top-level children | count | meaning |
| ---: | --- | ---: | --- |
| 1 | `div[sense-group]` + `div[attribution]` | 137,501 | one POS group, no forms table |
| 2 | `div[sense-group]` + `div[forms]` + `div[attribution]` | 121,593 | one POS group + forms table |
| 3 | `ul[sense-groups]` + `div[attribution]` | 38,685 | several POS groups (forms, if any, is the last `li` inside the `ul`) |
| 4 | `div[redirect-glossary]` + raw array | 138,502 | redirect row |
| 5 | `div[redirect-glossary]` | 1,086 | redirect row without payload |

There is **no** top-level `li`, `span`, `ol` or bare text. `259,094 + 38,685 = 297,779` non-redirect
rows, which equals the `attribution` count exactly.

---

## 3. Node inventory

### 3.1 Element tags (full file)

| tag | count | notes |
| --- | ---: | --- |
| `div` | 1,731,277 | 1,621,438 carry `data.content`; 109,839 carry **no `data`** (wrapper, §5.2) |
| `span` | 1,076,042 | 659,291 carry `data.class=tag`; see §3.6 |
| `li` | 1,051,533 | 891,784 have no `data` (643,671 glossary items + 247,986 forms variants + 127 node-array variants) |
| `ruby` | 765,289 | always `content: [<str>, {tag:"rt"}]` |
| `rt` | 765,289 | always a string |
| `a` | 546,888 | `content`: str 368,465, array 172,294, `{tag:"ruby"}` 6,129 |
| `ul` | 498,557 | `glossary` 357,045 + `forms` 102,827 + `sense-groups` 38,685 |
| `th` | 236,170 | str 168,197, empty 43,876, `span` 22,478, array 1,619 |
| `td` | 182,012 | `span` 146,841, empty 35,171 (no text ever) |
| `tr` | 128,985 | `forms-header-row` 43,738 + `forms-col-senses-row` 1,336 + 83,911 plain |
| `table` | 43,738 | one per forms table |
| `ol` | 36,751 | numbered senses only |
| `img` | 627 | 444 graphic + 183 inline gaiji |

Totals: 7,063,158 objects (every one has a `tag`), 3,100,348 arrays, 1,518,232 strings.
No other tags exist — no `b`, `i`, `em`, `details`, `summary`, `p`, `br`, `h*`.

`ol` child counts: 4,447 with one `li`, 24,296 with two, 5,184 with three, then a long tail up to 27.
An `ol` with a single `li` happens when a multi-group row continues its numbering in a group that
has only one sense.

### 3.2 `data.content` values (`data-sc-content`), 41 of them

Path notation: `SC` = `structured-content.content`; `SG` = `div[sense-group]` **or**
`li[sense-group]`; `SE` = `div[sense]` **or** `li[sense]`.

| `data.content` | tag(s) | count | where | text |
| --- | --- | ---: | --- | --- |
| `part-of-speech-info` | `span` | 393,665 | `SG` first children (div 318,324 / li 75,341) | **English** label, `title` = English tooltip |
| `sense` | `div` / `li` | 357,120 | `SG` / `SG > ol` | structural |
| `glossary` | `ul` | 357,045 | `SG > SE` first child | contains English `li` |
| `sense-group` | `div` / `li` | 311,067 | `SC` / `SC > ul[sense-groups]` | structural |
| `attribution` | `div` | 297,779 | `SC`, always last | English link text (`JMdict`, `Tatoeba`) + `[n]` refs |
| `forms` | `div` / `li` | 146,565 | `SC` (121,593) / last `li` of `ul[sense-groups]` (24,972) | structural |
| `forms-label` | `span` | 146,565 | first child of `forms` | **English** `forms` (always) |
| `redirect-glossary` | `div` | 139,588 | `SC` (object content) | Japanese target + `⟶` |
| `extra-info` | `div` | 116,865 | `SG > SE` second child | structural |
| `misc-info` | `span` | 68,336 | `SG` (59,551) and `SE` (8,785) | **English** label |
| `reference-label` | `span` | 56,970 | inside `xref-content` / `antonym-content` | **English** `See also` / `Antonym` |
| `xref` | `div` | 55,464 | `extra-info` child (often wrapped) | structural |
| `xref-content` | `div` | 55,464 | `xref` child 0 | holds label + Japanese link |
| `xref-glossary` | `div` | 55,464 | `xref` child 1 | **English** gloss of target |
| `example-keyword` | `span` | 51,595 | inside `example-sentence-a` | Japanese matched surface (may wrap `ruby`) |
| `example-sentence` | `div` | 51,331 | `extra-info` child | structural |
| `example-sentence-a` | `div` | 51,331 | `example-sentence` child 0 | **Japanese** sentence |
| `example-sentence-b` | `div` | 51,331 | `example-sentence` child 1 | **English** translation (+ footnote) |
| `field-info` | `span` | 45,630 | `SG` (40,130) and `SE` (5,500) | **English** label |
| `forms-header-row` | `tr` | 43,738 | `forms > table` child 0 | Japanese forms |
| `sense-groups` | `ul` | 38,685 | `SC` | structural |
| `sense-note` | `div` | 12,534 | `extra-info` child | structural |
| `sense-note-label` | `div` | 12,534 | `sense-note` child 0 | **English** `Note` |
| `sense-note-content` | `div` | 12,534 | `sense-note` child 1 | **English** note |
| `lang-source` | `div` | 10,589 | `extra-info` child | structural |
| `lang-source-label` | `div` | 10,589 | `lang-source` child 0 | **English** `Language of Origin` |
| `lang-source-content` | `div` | 10,589 | `lang-source` child 1 | **mixed**: `Portuguese: "espada"` |
| `attribution-footnote` | `span` | 10,472 | `example-sentence-b` tail | `[1]`…`[39]` |
| `forms-row-senses` | `th` | 6,820 | `forms > table > tr` first cell | marker `＊` (+ English `title`) |
| `info-gloss` | `div` | 5,681 | `extra-info` child | structural |
| `info-gloss-label` | `div` | 5,681 | `info-gloss` child 0 | **English** `Explanation` / `Literally` / `Figuratively` |
| `info-gloss-content` | `div` | 5,681 | `info-gloss` child 1 | **English** |
| `lang-source-wasei` | `span` | 4,147 | inside `lang-source-content` | **English** `wasei` (+ `title`) |
| `antonym` | `div` | 1,506 | `extra-info` child | structural |
| `antonym-content` | `div` | 1,506 | `antonym` child 0 | holds `Antonym` + Japanese link |
| `antonym-glossary` | `div` | 1,506 | `antonym` child 1 | **English** gloss of target |
| `forms-col-senses-row` | `tr` | 1,336 | `forms > table` child 0 | column headings for sense numbers |
| `dialect-info` | `span` | 948 | `SG` (791) and `SE` (157) | **English** label |
| `graphic` | `div` | 444 | `extra-info` child | structural |
| `graphic-attribution` | `div` | 444 | `graphic` child 1 | English/CC attribution text |
| `registered-trademark` | `span` | 44 | inside `glossary > li` | `®` |

Sum = 3,007,183 = number of nodes carrying `data.content`. Nothing else carries it.

Per-sense `misc-info` / `field-info` / `dialect-info` (8,785 + 5,500 + 157 = 14,442 spans) are the
one place tags appear *below* the group: `SG > SE` directly precedes the `glossary` `ul`.

### 3.3 `data.class` values (`data-sc-class`), 12 of them

| `data.class` | tag | count | where | text |
| --- | --- | ---: | --- | --- |
| `tag` | `span` | 659,291 | POS/misc/field/dialect/forms-label/wasei spans | English label |
| `extra-box` | `div` | 137,105 | `xref`, `antonym`, `sense-note`, `info-gloss`, `lang-source`, `example-sentence`, `graphic` | structural |
| `extra-label` | `div` | 28,804 | `*-label` children | English label text |
| `extra-content` | `div` | 28,804 | `*-content` children | English body text |
| `form-valid` | `td` | 99,254 | forms table cells | none |
| `form-special` | `span` | 23,757 | forms headers (`∅`, `〈`, `〉`, `〔`, `〕`), `th` cells | marker text |
| `form-rare` | `td` | 21,997 | forms table cells | none |
| `form-pri` | `td` | 11,035 | forms table cells | none |
| `form-irr` | `td` | 6,594 | forms table cells | none |
| `form-out` | `td` | 5,631 | forms table cells | none |
| `form-old` | `td` | 2,330 | forms table cells | none |
| `old-character` | `span` | 1,811 | inside `th` content arrays | Japanese/old glyph + English `title` |

No node has an empty `data` object. `data.class` and `data.content` may coexist (`extra-box` + box
kind; `tag` + info kind). `td[data.class=form-*]` draws its `△✕古旧▽◇` marker from CSS
`::before`, never from text.

### 3.4 Tag spans: `data.code`

508,579 tag spans, **226 distinct codes**, each code with **exactly one** label and **exactly one**
tooltip in this release (verified: 0 codes with multiple labels or titles).

```json
{"tag": "span", "title": "noun (common) (futsuumeishi)",
 "data": {"class": "tag", "code": "n", "content": "part-of-speech-info"}, "content": "noun"}
```

Top codes by count: `n` 258,629 · `uk` 23,728 · `exp` 20,549 · `vs` 19,568 · `vt` 14,400 ·
`comp` 14,035 · `vi` 13,079 · `adj-no` 11,115 · `adj-na` 8,055 · `adv` 7,901 · `v1` 6,709 ·
`abbr` 5,906 · `arch` 5,893 · `v5r` 4,667 · `rare` 4,261 · `col` 3,964 · `hist` 3,818 ·
`adv-to` 3,772 · `adj-i` 3,598 · `food` 3,554 · `on-mim` 3,524 · `v5s` 3,450 · `med` 3,253.
The remaining 203 codes (down to `v2w-s` with a single occurrence) are in
[`../data/tag-codes.json`](../data/tag-codes.json).

Absent from all 219 banks, so never plan a translation for them: `obsc` (this release writes `obs`,
983), `expr`, and `v5-s` (which exists only as a `rules` value on one row, never as a tag code).
Present and commonly needed: `prt` 280 *particle*, `aux` 72 *auxiliary*, `conj` 484 *conjunction*,
`int` 1,590 *interjection*, `adj-pn` 298 *pre-nominal adjectival*, `pref` 490 *prefix*, `suf` 803
*suffix*, `vs-i` 374 *suru verb - included*, `aux-v` 238, `aux-adj` 16, `cop` 23, `ctr` 441,
`v5k-s` 136.

Four `data.content` kinds share this shape and differ only in `content`:

| `data.content` | count | label examples |
| --- | ---: | --- |
| `part-of-speech-info` | 393,665 | `noun`, `5-dan`, `adjective`, `suru`, `intransitive` |
| `misc-info` | 68,336 | `kana`, `archaic`, `colloquial`, `abbr.`, `mimetic` |
| `field-info` | 45,630 | `computing`, `food`, `medical`, `Buddhism` |
| `dialect-info` | 948 | `Kansai`, `Ōsaka`, `Ryūkyū` |

Two more `class=tag` spans are **not** tag codes: `forms-label` (146,565, always
`content: "forms"`, always `title: "spelling and reading variants"`) and
`lang-source-wasei` (4,147, `content: "wasei"`, `title: "Loanwords coined in Japan"`). Neither has
`data.code`.

### 3.5 Attributes

| attribute | on | count | value |
| --- | --- | ---: | --- |
| `title` | `span` only | 834,547 | English tooltip; 385 distinct strings; 659,291 on `class=tag` spans (=508,579 codes + 146,565 forms-label + 4,147 wasei) |
| `href` | `a` | 546,888 | see below |
| `lang` | `span` 163,970, `div` 139,588, `a` 56,970, `ul` 38,685 | 399,213 | `ja` 290,912 / `en` 108,301 |
| `colSpan` | `th` | 2,532 | integers (`2`) |
| `rowSpan` | `th` | 1,336 | integers (`2`) |
| `height`,`width`,`sizeUnits`,`appearance`,`collapsible`,`collapsed`,`background`,`path` | `img` | 627 each | see §4.18 |
| `alt` | `img` | 183 | single glyph (`牜`) |

`style` appears on 98,026 nodes, always with exactly one key, `listStyleType`, always a quoted
circled digit: `{"listStyleType": "\"①\""}`. See §5.3.

`href` targets:

| kind | count | example |
| --- | ---: | --- |
| `https://www.edrdg.org/jmwsgi/entr.py?svc=jmdict&q=<seq>` | 297,779 | attribution `JMdict` |
| `?query=…&wildcards=off[&primary_reading=…]` | 196,558 | internal lookup (xref 55,464 + antonym 1,506 + redirect 139,588) |
| `https://tatoeba.org/en/sentences/show/<id>` | 51,331 | attribution `Tatoeba` |
| `wikimedia.org` | 687 | graphic attribution |
| `creativecommons.org` | 384 | licence link |
| other | 149 | en/ja/de/nl wikipedia, flickr, wikidata, npa.go.jp, … |

### 3.6 `span` shapes (exhaustive)

| shape | count | example |
| --- | ---: | --- |
| `data.content` + `title`, string content | 659,291 | tag spans |
| no `data`, `title`, node content | 154,548 | `td > span[title="valid form/reading combination"]` (146,841) + `th` old-character wrappers (7,707) |
| `data.content`, no `title`, string | 89,310 | `reference-label` 56,970 + `attribution-footnote` 10,472 + `example-keyword` 21,824 + `registered-trademark` 44 |
| no `data`, no `title`, string | 55,669 | `span[lang=ja]` in `example-sentence-a` (51,331) + `span[lang=ja]` inside forms headers (4,338) |
| no `data`, no `title`, node content | 51,331 | `span[lang=en]` in `example-sentence-b` |
| `data.content`, no `title`, node content | 29,771 | `example-keyword` wrapping `ruby` (1,917) or an array (27,854) |
| `data.class` only, string | 15,414 | `form-special` `〈` `〉` `〔` `〕` |
| no `data`, `title`, string | 10,554 | `th > span[title="reading applies to every sense number above"]` `＊` |
| `data.class` only + `title`, string | 10,154 | `form-special` `∅`, `old-character` glyphs |

---

## 4. Canonical shapes (verbatim from the data)

All snippets below are exact subtrees; `…` only ever replaces *sibling arrays* that are elided for
length, never a key.

### 4.1 One POS group, no forms — `div[sense-group]`

Row 〃 (seq 1000040). `sense` holds an object because the group has a single sense:

```json
{"tag": "div", "data": {"content": "sense-group"}, "content": [
  {"tag": "span", "title": "noun (common) (futsuumeishi)",
   "data": {"class": "tag", "code": "n", "content": "part-of-speech-info"}, "content": "noun"},
  {"tag": "div", "data": {"content": "sense"}, "content":
    {"tag": "ul", "data": {"content": "glossary"}, "content":
      {"tag": "li", "content": "ditto mark"}}}]}
```

Note: tag spans are **bare children of the group**, the `sense` is the **last** child, and the
`glossary` `ul` content is an **object**, not an array.

### 4.2 Several POS groups — `ul[sense-groups]` with `ol`

己 (seq 2174450), first group, first two senses:

```json
{"tag": "ul", "lang": "ja", "data": {"content": "sense-groups"}, "content": [
  {"tag": "li", "data": {"content": "sense-group"}, "content": [
    {"tag": "span", "title": "pronoun",
     "data": {"class": "tag", "code": "pn", "content": "part-of-speech-info"}, "content": "pronoun"},
    {"tag": "span", "title": "archaic",
     "data": {"class": "tag", "code": "arch", "content": "misc-info"}, "content": "archaic"},
    {"tag": "ol", "content": [
      {"tag": "li", "style": {"listStyleType": "\"①\""}, "data": {"content": "sense"}, "content":
        {"tag": "ul", "data": {"content": "glossary"}, "content": {"tag": "li", "content": "I"}}},
      {"tag": "li", "style": {"listStyleType": "\"②\""}, "data": {"content": "sense"}, "content":
        {"tag": "ul", "data": {"content": "glossary"}, "content": {"tag": "li", "content": "you"}}}]}]}]}
```

### 4.3 Several POS groups, one sense each — numbered `li[sense-group]`

あそこ (seq 1000320): the `li[sense-group]` itself carries the glyph and holds a `div[sense]`.

```json
{"tag": "ul", "lang": "ja", "data": {"content": "sense-groups"}, "content": [
  {"tag": "li", "style": {"listStyleType": "\"①\""}, "data": {"content": "sense-group"}, "content": [
    {"tag": "span", "title": "pronoun", "data": {"class": "tag", "code": "pn",
     "content": "part-of-speech-info"}, "content": "pronoun"},
    {"tag": "span", "title": "word usually written using kana alone",
     "data": {"class": "tag", "code": "uk", "content": "misc-info"}, "content": "kana"},
    {"tag": "div", "data": {"content": "sense"}, "content": [
      {"tag": "ul", "data": {"content": "glossary"}, "content": [
        {"tag": "li", "content": "there"}, {"tag": "li", "content": "over there"},
        {"tag": "li", "content": "that place"}, {"tag": "li", "content": "yonder"},
        {"tag": "li", "content": "you-know-where"}]},
      {"tag": "div", "data": {"content": "extra-info"}, "content": [ … ]}]}]},
  {"tag": "li", "style": {"listStyleType": "\"②\""}, "data": {"content": "sense-group"}, "content": [ … ]}]}
```

…and after `③` comes the trailing `li[forms]` (§5.4).

### 4.4 Sense with extras — `extra-info` (double wrapper)

The normal shape is `extra-info` → **plain `div` with no `data`** → `div.extra-box`:

```json
{"tag": "div", "data": {"content": "sense"}, "content": [
  {"tag": "ul", "data": {"content": "glossary"}, "content": {"tag": "li", "content": "school"}},
  {"tag": "div", "data": {"content": "extra-info"}, "content":
    {"tag": "div", "content":
      {"tag": "div", "data": {"class": "extra-box", "content": "example-sentence",
                             "sentence-key": "学校", "source": "222600", "source-type": "tat"},
       "content": [ … ]}}}]}
```

`extra-info` content may instead be an **array** whose children alternate between bare extra-boxes
and wrappers, and a wrapper may hold several boxes (あそこ, seq 1000320):

```json
{"tag": "div", "data": {"content": "extra-info"}, "content": [
  {"tag": "div", "data": {"class": "extra-box", "content": "sense-note"}, "content": [ … ]},
  {"tag": "div", "content": [
    {"tag": "div", "data": {"class": "extra-box", "content": "xref"}, "content": [ … ]},
    {"tag": "div", "data": {"class": "extra-box", "content": "xref"}, "content": [ … ]}]}]}
```

Counts: `extra-info` object 101,799 / array 15,066. The 109,839 plain wrappers break down as
single-box (107,063) and multi-box (2,776). A child of `extra-info` is a wrapper in 84,782 cases and
a bare extra-box in 14,241 cases (single child), and mixed inside arrays (6,683 `direct,wrapped`,
5,812 `wrapped,wrapped`, 509 `wrapped,direct`, …).

### 4.5 Glossary `ul`: object vs array

```json
{"tag": "ul", "data": {"content": "glossary"}, "content": {"tag": "li", "content": "cat"}}
```

```json
{"tag": "ul", "data": {"content": "glossary"}, "content": [
  {"tag": "li", "content": "crooked"},
  {"tag": "li", "content": "vicious"},
  {"tag": "li", "content": "wicked"},
  {"tag": "li", "content": "nasty"},
  {"tag": "li", "content": "unscrupulous"},
  {"tag": "li", "content": "dishonest"}]}
```

188,176 object / 168,869 array. Both mean the same thing; a transformer must normalize.

Numbers inside glosses stay as text: `"① honorific/polite/humble prefix"` (see the xref-glossary in
する). `®` is a `span[data.content=registered-trademark]` inside the `li`.

### 4.6 Example without attribution footnote

ＣＤプレーヤー (seq 1000110):

```json
{"tag": "div", "data": {"class": "extra-box", "content": "example-sentence",
                        "sentence-key": "ＣＤプレイヤー", "source": "162365", "source-type": "tat"},
 "content": [
  {"tag": "div", "data": {"content": "example-sentence-a"}, "content":
    {"tag": "span", "lang": "ja", "content": [
      {"tag": "ruby", "content": ["私", {"tag": "rt", "content": "わたし"}]},
      "は、この",
      {"tag": "span", "data": {"content": "example-keyword"}, "content":
        [{"tag": "ruby", "content": ["ＣＤ", {"tag": "rt", "content": "シーディー"}]}, "プレイヤー"]},
      "をただで",
      {"tag": "ruby", "content": ["得", {"tag": "rt", "content": "え"}]},
      "ました。"]}},
  {"tag": "div", "data": {"content": "example-sentence-b"}, "content":
    {"tag": "span", "lang": "en", "content": "I got this CD player for free."}}]}
```

`extra-box` carries three extra `data` keys here: `sentence-key` (the inflected surface that the
example illustrates), `source` (Tatoeba id), `source-type` (`"tat"`). All three are strings and occur
exactly 51,331 times, always together, never on any other node. `sentence-key` is the only
hyphenated `data` key in the archive, so Yomitan drops it when converting `data` to `data-sc-*`,
while DSM keeps it as `data-sc-sentence-key` (`yomitan-format.md` §4.3) — cosmetic either way, but
do not rename it to camelCase, or the two consumers stop agreeing.

### 4.7 Example with attribution footnote

あくどい (seq 1000260). `example-sentence-b` becomes an **array** `[translation, footnote]`:

```json
{"tag": "div", "data": {"content": "example-sentence-b"}, "content": [
  {"tag": "span", "lang": "en", "content": "The princess was wearing too much makeup."},
  {"tag": "span", "data": {"content": "attribution-footnote"}, "content": "[1]"}]}
```

Footnotes exist only when a row has several Tatoeba examples; `[1]`…`[39]`, 10,472 total.
`example-sentence-b`: object 40,859 / array 10,472.

### 4.8 `sense-note`

```json
{"tag": "div", "data": {"class": "extra-box", "content": "sense-note"}, "content": [
  {"tag": "div", "data": {"class": "extra-label", "content": "sense-note-label"}, "content": "Note"},
  {"tag": "div", "data": {"class": "extra-content", "content": "sense-note-content"},
   "content": "as 〜にする,〜とする"}]}
```

`Note` is the only label (12,534). Content is Japanese-bearing in some rows (`as 〜にする`), English
in others (`place physically distant from both speaker and listener`) — it is the **same** node kind
for both, so this field needs judgement, not a blanket replace. One row (ヾ) has
`sense-note-content` as an **array** holding an `img` gaiji plus text; it is the only such case.

### 4.9 `xref`

```json
{"tag": "div", "data": {"class": "extra-box", "content": "xref"}, "content": [
  {"tag": "div", "data": {"content": "xref-content"}, "content": [
    {"tag": "span", "lang": "en", "data": {"content": "reference-label"}, "content": "See also"},
    {"tag": "a", "lang": "ja",
     "href": "?query=%E4%B8%B8&wildcards=off&primary_reading=%E3%81%BE%E3%82%8B",
     "content": {"tag": "ruby", "content": ["丸", {"tag": "rt", "content": "まる"}]}}]},
  {"tag": "div", "data": {"content": "xref-glossary"}, "content": "① circle"}]}
```

`a` content is an array when the target has several characters (`["お", ruby, "いします"]`), a ruby
object when it is one kanji, a plain string when kana-only. `xref-content` always holds exactly one
`a` (55,464 / 55,464).

### 4.10 `antonym`

```json
{"tag": "div", "data": {"class": "extra-box", "content": "antonym"}, "content": [
  {"tag": "div", "data": {"content": "antonym-content"}, "content": [
    {"tag": "span", "lang": "en", "data": {"content": "reference-label"}, "content": "Antonym"},
    {"tag": "a", "lang": "ja", "href": "?query=%E3%83%AB%E3%83%BC%E3%83%A9%E3%83%AB&wildcards=off",
     "content": "ルーラル"}]},
  {"tag": "div", "data": {"content": "antonym-glossary"}, "content": "rural"}]}
```

Exactly the `xref` shape with `antonym` in the three `data.content` values and `Antonym` as label
(1,506 rows).

### 4.11 Forms table

あそこ (seq 1000320), exact header row plus the first body row:

```json
{"tag": "li", "data": {"content": "forms"}, "content": [
  {"tag": "span", "title": "spelling and reading variants",
   "data": {"class": "tag", "content": "forms-label"}, "content": "forms"},
  {"tag": "table", "content": [
    {"tag": "tr", "data": {"content": "forms-header-row"}, "content": [
      {"tag": "th", "colSpan": 2},
      {"tag": "th", "content": {"tag": "span", "title": "no associated kanji forms",
       "data": {"class": "form-special"}, "content": "∅"}},
      {"tag": "th", "content": "彼処"},
      {"tag": "th", "content": "彼所"}]},
    {"tag": "tr", "content": [
      {"tag": "th", "data": {"content": "forms-row-senses"},
       "content": {"tag": "span", "title": "reading applies to every sense number above",
                   "content": "＊"}},
      {"tag": "th", "content": "あそこ"},
      {"tag": "td", "data": {"class": "form-pri"},
       "content": {"tag": "span", "title": "high priority form"}},
      {"tag": "td", "data": {"class": "form-rare"},
       "content": {"tag": "span", "title": "rarely used form"}},
      {"tag": "td", "data": {"class": "form-rare"},
       "content": {"tag": "span", "title": "rarely used form"}}]},
    …]}]}
```

Table anatomy: row 0 is `forms-header-row` (first `th` may be empty with `colSpan`), each body row
starts with `th` (reading) optionally preceded by `th[forms-row-senses]`, and every remaining cell is
`td[data.class=form-*]` holding an **empty** `span[title]` — the `△ ✕ 古 旧 ▽ ◇` glyph comes from
CSS `::before` on `td[data-sc-class=form-pri] > span` etc. `td` with **no** content and no class marks
a missing combination.

### 4.12 Forms list (`ul`) — no table

々 (seq 1000060). Used when there is no priority/validity information:

```json
{"tag": "div", "data": {"content": "forms"}, "content": [
  {"tag": "span", "title": "spelling and reading variants",
   "data": {"class": "tag", "content": "forms-label"}, "content": "forms"},
  {"tag": "ul", "content": [{"tag": "li", "content": "々"}, {"tag": "li", "content": "ノマ"}]}]}
```

`forms` children are exactly two nodes: `span[forms-label]` then `ul` (102,827 rows) or `table`
(43,738 rows). `ul` content is an array of 2–12 `li` (8 rows have a single `li` object); 127 `li`
carry a node array instead of a string (ruby variants).

### 4.13 Forms with a senses column

半片 (seq 1010230). `forms-col-senses-row` precedes the header row and labels each column:

```json
{"tag": "tr", "data": {"content": "forms-col-senses-row"}, "content": [
  {"tag": "th", "rowSpan": 2},
  {"tag": "th", "content": {"tag": "span", "title": "form applies to every sense number above",
                            "content": "＊"}},
  {"tag": "th", "content": {"tag": "span", "title": "form applies only to this sense number",
                            "content": "①"}}]}
```

`forms-row-senses` inside body rows carries a marker in a `span[title]`: `＊` + *"reading applies to
every sense number above"* (the usual case), or one or more circled numbers + *"reading applies only
to these sense numbers"* (`①`, `①③`, …). 6,820 occurrences.

### 4.14 Attribution footer

Single source (most rows):

```json
{"tag": "div", "data": {"content": "attribution"}, "content":
  {"tag": "a", "href": "https://www.edrdg.org/jmwsgi/entr.py?svc=jmdict&q=2698030",
   "content": "JMdict"}}
```

With Tatoeba:

```json
{"tag": "div", "data": {"content": "attribution"}, "content": [
  {"tag": "a", "href": "https://www.edrdg.org/jmwsgi/entr.py?svc=jmdict&q=1514320", "content": "JMdict"},
  " | ",
  {"tag": "a", "href": "https://tatoeba.org/en/sentences/show/231584", "content": "Tatoeba"}]}
```

With footnotes (する, seq 1157170):

```json
{"tag": "div", "data": {"content": "attribution"}, "content": [
  {"tag": "a", "href": "https://www.edrdg.org/jmwsgi/entr.py?svc=jmdict&q=1157170", "content": "JMdict"},
  " | Tatoeba ",
  {"tag": "a", "href": "https://tatoeba.org/en/sentences/show/236605", "content": "[1]"},
  {"tag": "a", "href": "https://tatoeba.org/en/sentences/show/204729", "content": "[2]"}]}
```

Shapes: `(a)` 253,040 · `(a, " | ", a)` 40,859 · longer `(a, " | Tatoeba ", a, a, …)` up to 11 links.
The literal separators are `" | "` (40,859) and `" | Tatoeba "` (3,880).

### 4.15 Ruby and `example-keyword`

```json
{"tag": "ruby", "content": ["歩", {"tag": "rt", "content": "ある"}]}
```

```json
{"tag": "span", "data": {"content": "example-keyword"}, "content":
  [{"tag": "ruby", "content": ["ＣＤ", {"tag": "rt", "content": "シーディー"}]}, "プレイヤー"]}
```

`example-keyword` content: string 21,824, array 27,854, ruby object 1,917. It wraps the inflected
surface that the example illustrates; 51,072 examples have one, 256 have two, 3 have three, 2 have
four. `ruby` is always `[string, rt]`; `rt` is always a string.

### 4.16 `?query=` link (internal lookup)

```json
{"tag": "a", "lang": "ja",
 "href": "?query=%E4%B8%80%E3%81%AE%E5%AD%97%E7%82%B9&wildcards=off&primary_reading=%E3%81%84%E3%81%A1%E3%81%AE%E3%81%98%E3%81%A6%E3%82%93",
 "content": [{"tag": "ruby", "content": ["一", {"tag": "rt", "content": "いち"}]},
             "の",
             {"tag": "ruby", "content": ["字", {"tag": "rt", "content": "じ"}]},
             {"tag": "ruby", "content": ["点", {"tag": "rt", "content": "てん"}]}]}
```

`query` is percent-encoded. `primary_reading` is present **iff** the decoded `query` contains a
kanji: 180,223 links with kanji all carry it (178,999 kanji-only + 1,224 mixed like `〇〇`), and all
16,335 kana-only links (`?query=やまびこ&wildcards=off`) omit it. Zero exceptions. The link *text*
is irrelevant — `どこ` links to `?query=何処&primary_reading=どこ`.

### 4.17 Redirect

```json
{"tag": "div", "lang": "ja", "data": {"content": "redirect-glossary"}, "content":
  ["⟶",
   {"tag": "a", "href": "?query=%EF%BC%AE%E9%9F%BF&wildcards=off&primary_reading=%E3%82%A8%E3%83%8C%E3%81%8D%E3%82%87%E3%81%86",
    "content": [{"tag": "ruby", "content": ["Ｎ", {"tag": "rt", "content": "エヌ"}]},
                {"tag": "ruby", "content": ["響", {"tag": "rt", "content": "きょう"}]}]}]}
```

Always `["⟶", a]` (139,588). Content of the whole `structured-content` is this object, **not a
list**.

### 4.18 `info-gloss`, `lang-source`, `graphic`

```json
{"tag": "div", "data": {"class": "extra-box", "content": "info-gloss"}, "content": [
  {"tag": "div", "data": {"class": "extra-label", "content": "info-gloss-label"}, "content": "Explanation"},
  {"tag": "div", "data": {"class": "extra-content", "content": "info-gloss-content"},
   "content": "voiced repetition mark in katakana"}]}
```

```json
{"tag": "div", "data": {"class": "extra-box", "content": "lang-source"}, "content": [
  {"tag": "div", "data": {"class": "extra-label", "content": "lang-source-label"},
   "content": "Language of Origin"},
  {"tag": "div", "data": {"class": "extra-content", "content": "lang-source-content"},
   "content": "Portuguese: \"espada\""}]}
```

`lang-source-content` is an **array** in the 4,147 wasei rows:

```json
{"tag": "div", "data": {"class": "extra-content", "content": "lang-source-content"}, "content": [
  "English: \"ice smack\"",
  {"tag": "span", "title": "Loanwords coined in Japan",
   "data": {"class": "tag", "content": "lang-source-wasei"}, "content": "wasei"}]}
```

```json
{"tag": "div", "data": {"content": "graphic"}, "content": [
  {"tag": "img", "height": 250.0, "width": 253.12, "sizeUnits": "px", "appearance": "auto",
   "collapsible": false, "collapsed": false, "background": true,
   "path": "jitendex/graphics/bb516c272145714035ab4a8ce53787cd.avif"},
  {"tag": "div", "data": {"content": "graphic-attribution"}, "content": [
    {"tag": "a", "href": "https://commons.wikimedia.org/wiki/File:Pieris_japonica_10.jpg",
     "content": "Pieris japonica at the University of California Botanical Garden"},
    " by ",
    {"tag": "a", "href": "https://commons.wikimedia.org/wiki/User:Stan_Shebs", "content": "Stan Shebs"},
    " (",
    {"tag": "a", "href": "https://creativecommons.org/licenses/by-sa/3.0/", "content": "CC BY-SA 3.0"},
    ")"]}]}
```

The 183 inline gaiji use a different `img` contract (no `background`, `sizeUnits: "em"`, `alt`):

```json
{"tag": "img", "height": 1.0, "width": 1.0, "sizeUnits": "em", "appearance": "monochrome",
 "alt": "牜", "collapsible": false, "collapsed": false, "background": false,
 "path": "jitendex/HanaMinA/0725c.svg"}
```

### 4.19 `th` with old-character spans

```json
{"tag": "th", "content": ["に",
  {"tag": "span", "title": "對 is the old character form of 対",
   "data": {"class": "old-character"}, "content": "對"},
  "して"]}
```

### 4.20 Tag span variants

```json
{"tag": "span", "title": "unclassified",
 "data": {"class": "tag", "code": "unc", "content": "part-of-speech-info"}, "content": "unclass"}
```

```json
{"tag": "span", "title": "spelling and reading variants",
 "data": {"class": "tag", "content": "forms-label"}, "content": "forms"}
```

```json
{"tag": "span", "title": "Loanwords coined in Japan",
 "data": {"class": "tag", "content": "lang-source-wasei"}, "content": "wasei"}
```

---

## 5. Edge cases

### 5.1 Redirect rows have no senses at all

139,588 rows (31.9 %) go straight to `div[redirect-glossary]`. They have no `sense-group`, no
`sense`, no `glossary`, no tags. 1,086 have no `"redirected from …"` payload. A transformer that
indexes `sense[i]` will drop a third of the dictionary.

### 5.2 The plain `div` wrapper (no `data`)

109,839 `div`s have **no `data` key at all**. They are pure grouping nodes:

* single extra box: `extra-info` → `div` → `div.extra-box` (107,063)
* several extra boxes: `extra-info` → `div` → `[div.extra-box, div.extra-box]` (2,776)

`extra-info.content` may be an object (`101,799`) **or** an array (`15,066`), and even inside an
array a child may be a bare extra-box (`14,241` single-child cases) or a wrapper. Any code doing
`node["data"]["content"]` on every child crashes on 109,839 nodes.

### 5.3 Numbering: `style.listStyleType` glyphs, on two different nodes

98,026 nodes carry `{"style": {"listStyleType": "\"①\""}}`, all of them `li`:

| carrier | count | when |
| --- | ---: | --- |
| `li[sense]` | 82,804 | the group has an `ol` (2+ senses) |
| `li[sense-group]` | 15,222 | the group has exactly one `div[sense]` (and the row uses `ul[sense-groups]`) |

Verified rule: every `li[sense-group]` that carries a style has exactly **1** `div[sense]` child, and
every group with an `ol` is un-styled. No row mixes the two styles: `ul[sense-groups]` is either all
`ol` groups (31,664 rows) or all numbered groups (7,021 rows), plus optionally a trailing `li[forms]`.

Numbering is **continuous across groups within a row** — する (seq 1157170) runs ①…⑰ over five
groups — so the glyph is data, not decoration. Highest glyph `㉗`. Counts per glyph, both
carriers summed:
① 38,685 · ② 38,685 · ③ 11,206 · ④ 4,301 · ⑤ 1,946 · ⑥ 1,036 · ⑦ 600 · ⑧ 379 · ⑨ 265 · ⑩ 184 ·
⑪ 133 · ⑫ 108 · ⑬ 91 · ⑭ 70 · ⑮ 63 · ⑯ 58 · ⑰ 50 · ⑱ 34 · ⑲ 32 · ⑳ 24 · ㉑ 16 · ㉒–㉕ 12 each ·
㉖ 8 · ㉗ 4.

### 5.4 `forms` is either a top-level `div` or an `li` inside `ul[sense-groups]`

| placement | count |
| --- | ---: |
| `div[forms]` at top level, between `sense-group` and `attribution` | 121,593 |
| `li[forms]` as the **last** child of `ul[sense-groups]` | 24,972 |

`li[forms]` is always last (verified on all 24,972). Rows with `ul[sense-groups]` but no forms: 2,925
array-content uls + 10,788 single-`li` object uls.

### 5.5 `content` is sometimes a string, sometimes an object, sometimes an array

| node | object | array | string |
| --- | ---: | ---: | ---: |
| `sense-group` | 0 | 311,067 | 0 |
| `sense` | 232,814 | 124,306 | 0 |
| `sense-groups` | 10,788 | 27,897 | 0 |
| `glossary` | 188,176 | 168,869 | 0 |
| `extra-info` | 101,799 | 15,066 | 0 |
| `attribution` | 253,040 | 44,739 | 0 |
| `example-sentence-b` | 40,859 | 10,472 | 0 |
| `example-keyword` | 1,917 | 27,854 | 21,824 |
| `lang-source-content` | 0 | 4,147 | 6,442 |
| `sense-note-content` | 0 | 1 | 12,533 |
| `forms-header-row` | 0 | 43,736 | 0 (2 rows hold a single `th` object) |
| `forms` | 0 | 146,565 | 0 |
| `redirect-glossary` | 0 | 139,588 | 0 |
| `glossary > ul` children | 188,176 `li` objects | 168,869 arrays of `li` | — |

There is **no** `glossary` node whose text is a plain string; the only string-level definition
payload is the redirect array (`§1`). A "single definition" entry is still
`ul[glossary] > li` with one `li`.

Nested `content` arrays (a list directly inside a list) **never** occur (0 found).

### 5.6 Multiple POS groups, multiple examples, multiple tags

* Multiple groups: 38,685 rows; up to 10 `li[sense-group]` in one `ul`.
* Multiple `example-sentence` boxes in one sense: 1 example 48,888 senses, 2 → 934, 3 → 111,
  4 → 41, 5 → 8, 6 → 4, 7 → 2. So "one example per sense" is false.
* Multiple tags on one sense: `misc-info`/`field-info`/`dialect-info` may repeat and may sit both on
  the group and on the sense (`misc-info ×3` + `field-info` + glossary + extra-info occurs).
* A sense with **no** `glossary`: 75 rows — 68 are the ヾゝゞ-style entries that carry only an
  `info-gloss` box (`sense` → `extra-info` → `info-gloss`), 4 with `misc-info` + `extra-info`,
  2 with `misc-info` + `dialect-info` + `extra-info`, 1 with two `misc-info` + `extra-info`.
  A transformer must tolerate `glossary` being absent.

### 5.7 Rows with only attribution or only forms

None. Every non-redirect row has at least one `sense`; `attribution` always accompanies a
`sense-group`/`sense-groups`. `forms` never appears without senses. (Verified: 0 rows.)

### 5.8 Attribution footnotes and English in unexpected places

* `attribution-footnote` (`[1]`…) is the only `span` besides `reference-label` that is English but
  carries `data.content` and no `title`.
* `span[lang=ja]` inside a forms header can contain English: `"あそこ・あすこ・アソコ only"` (4,338
  occurrences) — "only" is part of the string.
* `lang-source-content` mixes a language name, a foreign word and quotes: `Portuguese: "espada"`.
* `sense-note-content` mixes languages: `as 〜にする` (Japanese) vs `place physically distant from
  both speaker and listener` (English). 12,534 nodes, no marker distinguishing them.
* `graphic-attribution` is CC licence text with author names and URLs — legal text, do not rewrite.

---

## 6. Text classes: translate or keep

### 6.1 Translate (English)

| path | count | note |
| --- | ---: | --- |
| `ul[glossary] > li` text (any depth) | 643,671 | the definitions — replace each `li` string |
| `div[xref-glossary]` | 55,464 | English gloss of the xref target, often `"① …; …; …"` |
| `div[antonym-glossary]` | 1,506 | English gloss of the antonym |
| `span[lang=en]` inside `example-sentence-b` | 51,331 | the translation |
| `div[sense-note-content]` | 12,534 | mixed JP/EN — judge per node |
| `div[info-gloss-content]` | 5,681 | English explanation |
| `div[lang-source-content]` | 10,589 (6,442 str + 4,147 arr) | mixed: language name + loanword |
| `div[sense-note-label]` | 12,534 | `Note` |
| `div[info-gloss-label]` | 5,681 | `Explanation` 3,984, `Literally` 1,595, `Figuratively` 102 |
| `div[lang-source-label]` | 10,589 | `Language of Origin` |
| `span[reference-label]` | 56,970 | `See also` 55,464, `Antonym` 1,506 |
| `span[part-of-speech-info]` | 393,665 | label; from `tag-codes.json` |
| `span[misc-info]` | 68,336 | label; from `tag-codes.json` |
| `span[field-info]` | 45,630 | label; from `tag-codes.json` |
| `span[dialect-info]` | 948 | label; from `tag-codes.json` |
| `span[forms-label]` | 146,565 | `forms` |
| `span[lang-source-wasei]` | 4,147 | `wasei` |
| `title` attribute | 834,547 | 385 distinct strings; a full translation table is required |
| `attribution` link text | 297,779 + 51,331 | `JMdict` / `Tatoeba` — proper names, usually kept |

### 6.2 Keep (Japanese or structural)

| path | count | why |
| --- | ---: | --- |
| `ruby` base + `rt` | 765,289 | reading annotation |
| `span[lang=ja]` in `example-sentence-a` | 51,331 | the example sentence |
| `span[example-keyword]` | 51,595 | matched surface form |
| `div[example-sentence-a]` | 51,331 | wrapper |
| `a` inside `xref-content` / `antonym-content` / `redirect-glossary` | 56,970 + 139,588 | Japanese headword + `href` |
| `th` text in forms tables | 168,197 | spellings / readings |
| `li` in `forms > ul` | 247,986 | variant spellings |
| `span[old-character]` | 1,811 | old glyph |
| `span[form-special]` | 23,757 | `∅ 〈 〉 〔 〕` markers |
| `div[sense-note-content]` when it holds `as 〜にする` | — | Japanese note |
| `span[attribution-footnote]` | 10,472 | `[1]`…`[39]` |
| `span[registered-trademark]` | 44 | `®` |
| `img`, `td`, `tr`, `table`, `ol`, `ul`, `div` wrappers | — | structural |
| `style.listStyleType` | 98,026 | numbering |
| `data.code`, `data.class`, `data.content`, `href`, `lang`, `colSpan`, `rowSpan`, `sentence-key`, `source`, `source-type`, `path`, `appearance`, `collapsible`, `collapsed`, `background`, `sizeUnits`, `width`, `height`, `alt` | — | structure |

The `attribution` array separators are literal strings — a space, a pipe, a space (`" | "`, 40,859),
or a space, a pipe, `Tatoeba`, a space (`" | Tatoeba "`, 3,880) — and the footnote link texts are
`[1]`…`[39]` (44,739 array-shaped attributions in total). Keep them character for character.

`lang` must be **flipped** when the text is replaced: an example sentence is `ja` and must stay
`ja`; the translation is `en` and should become `ja` in a monolingual port. Mixed-language rows
(`sense-note-content`) cannot be flipped per node with one rule.

---

## 7. Transformer checklist

### 7.1 Walk rules

1. Iterate the row's **glossary array**, not just element 0. Emit element 1 unchanged if present.
2. `sc = entry["content"]`; normalize with `items()` (`str`/`dict`/`list` → list) before iterating.
   Never assume a list.
3. Descend through **every** dict, including dicts with no `data` key (109,839 wrappers).
4. A node is a *text leaf* only when `content` is a `str`. A node with `content` a dict/list is a
   container — do not replace it.
5. Identify leaves by `data.content` first, `tag` second, `data.class` third. `data.content` is
   authoritative; `data.class` never identifies a text role except `extra-box` boxes.

### 7.2 Replace exactly these

```
li                      whose nearest ancestor ul has data.content == "glossary"
div[data.content=xref-glossary]           (string content)
div[data.content=antonym-glossary]        (string content)
div[data.content=sense-note-content]      (string, 12,533 of 12,534; judge JP vs EN)
div[data.content=info-gloss-content]      (string)
div[data.content=sense-note-label]         "Note"
div[data.content=info-gloss-label]         "Explanation" | "Literally" | "Figuratively"
div[data.content=lang-source-label]        "Language of Origin"
span[data.content=reference-label]         "See also" | "Antonym"
span[lang=en]                              inside example-sentence-b
span[data.content=part-of-speech-info|misc-info|field-info|dialect-info]  label only, keep code
span[data.content=forms-label]             "forms"
span[data.content=lang-source-wasei]       "wasei"
title=                                     on any span: translate the tooltip
div[data.content=lang-source-content]      language name part only, keep the quoted loanword
```

### 7.3 Copy verbatim (never regenerate)

```
ruby, rt                    base text + reading
span[example-keyword]       keep the exact matched substring; if you alter the sentence,
                            rebuild the span around the new occurrence or drop the span
a[href^="?query="]          href is a lookup query — do not rewrite the URL
a[lang=ja]                  displayed headword inside xref/antonym/redirect
th text, li in forms ul     Japanese forms
td, span[form-special], span[old-character], img, style, colSpan, rowSpan
attribution + attribution-footnote + separators
registered-trademark
div[redirect-glossary]      unless you also rewrite the whole redirect (target + href)
```

### 7.4 Invariants to assert after transform

1. `len(glossary)` unchanged; `glossary[0]["type"] == "structured-content"`.
2. Same node count per row, same tag at every path, same `data.content`/`data.class`/`data.code`.
3. Same set of `href` values (byte-identical).
4. Same `style` values; number of `li[sense]` + `li[sense-group]` with `style` unchanged.
5. Same `lang` count per row; `example-sentence-b` span becomes `lang=ja`, `example-sentence-a`
   stays `ja`.
6. Every `li` under `ul[glossary]` still holds a non-empty string, unless the source `li` was empty
   (none are empty: 643,671 non-empty).
7. `json.dumps(transformed, ensure_ascii=False)` round-trips (no stray floats except `img`
   `width`/`height`, which are floats in the source too).

### 7.5 Things that will silently break rendering

* Flattening `glossary` `ul` content from object to list (harmless) but *also* flattening `sense`
  object → list. Yomitan renders both, but your diff tooling will lose the ability to compare.
* Replacing `span[example-keyword]` with plain text: the yellow highlight disappears.
* Replacing `li` text that contains a nested `span[registered-trademark]` with a plain string: the
  `®` loses its superscript style.
* Dropping `title` on tag spans: hovering the tag stops showing the explanation.
* Re-numbering `①`…: Jitendex's numbering is continuous across groups; a restart per group creates
  duplicate sense numbers that xrefs (`"① circle"`) still reference.
* Writing English into `th` cells: they are Japanese forms; `forms-table` alignment then lies.

---

## 8. Counts

### 8.1 Full file — node types

| tag | count |
| --- | ---: |
| `div` | 1,731,277 |
| `span` | 1,076,042 |
| `li` | 1,051,533 |
| `ruby` | 765,289 |
| `rt` | 765,289 |
| `a` | 546,888 |
| `ul` | 498,557 |
| `th` | 236,170 |
| `td` | 182,012 |
| `tr` | 128,985 |
| `table` | 43,738 |
| `ol` | 36,751 |
| `img` | 627 |

### 8.2 Deterministic sample — 5,468 rows (stride 80, all 219 banks)

| tag | count | share of full |
| --- | ---: | ---: |
| `div` | 21,704 | 1.25 % |
| `span` | 13,346 | 1.24 % |
| `li` | 13,277 | 1.26 % |
| `ruby` | 9,481 | 1.24 % |
| `rt` | 9,481 | 1.24 % |
| `a` | 6,833 | 1.25 % |
| `ul` | 6,298 | 1.26 % |
| `th` | 2,836 | 1.20 % |
| `td` | 2,157 | 1.19 % |
| `tr` | 1,533 | 1.19 % |
| `table` | 528 | 1.21 % |
| `ol` | 438 | 1.19 % |
| `img` | 13 | 2.07 % |

Sample `data.content` counts track the full-file ratios to within about 1 % (e.g. `glossary`
4,492 vs 4,464 expected, +0.6 %). `img` is the one outlier (13 vs ~8 expected) because graphics
cluster in botanical/zoological entries that a stride sample can over-hit; it is 0.06 % of nodes.
Full tables for both live in
[`../data/jitendex-inventory.json`](../data/jitendex-inventory.json) under `node_counts`,
`data_content_counts`, `sample.node_counts`, `sample.data_content_counts`.

### 8.3 Full file — `data.content`, `data.class`, attributes

See §3.2, §3.3, §3.5. Machine-readable: `data_content_counts`, `data_class_counts`,
`attribute_counts`, `data_key_counts`, `lang_counts`, `href_counts`, `style_counts`,
`content_kind_counts` in the inventory JSON.

### 8.4 Structure counters

| counter | value |
| --- | ---: |
| rows | 437,367 |
| object nodes | 7,063,158 |
| strings | 1,518,232 |
| arrays | 3,100,348 |
| senses | 357,120 |
| senses with `extra-info` | 116,865 |
| senses without `glossary` | 75 |
| glossary `ul` | 357,045 |
| redirects | 139,588 |
| tag spans | 508,579 (226 codes) |
| distinct `title` strings | 385 |

---

## 9. Verified entries

Every row below was re-read from its bank and inspected node by node.

| seq | headword | shape it proves |
| ---: | --- | --- |
| 1514320 | 歩く | `ul[sense-groups]` with **one** `li` (object content), `ol` with ①② senses, second sense `sense` content is a single `ul` object, `ul[glossary]` array of 3, `attribution` `["JMdict", " \| ", "Tatoeba"]` |
| 1157170 | 為る (する) | 5 `li[sense-group]` + `li[forms]` last; numbering ①…⑰ continuous over four `ol`s; a one-sense `ol` (⑮); `extra-info` arrays mixing bare and wrapped boxes; two `xref` in one wrapper; forms **table** with `∅` and `form-pri`/`form-rare`; footnoted attribution `[1]`…`[7]` |
| 1206730 | 学校 | `div[sense-group]` (single group), `div[sense]` with `ul` + `extra-info` wrapper, `ul[glossary]` object, example **without** footnote, `attribution` object |
| 2698030 | 猫 (reading ねこま) | `div[sense-group]` + `misc-info` (`arch`), `ul[glossary]` object, single `xref`, `attribution` object |
| 2820690 | いい | `ul[sense-groups]` with one `li`, five numbered senses, `sense-note` + `example-sentence` + `xref` in one `extra-info` array (`direct, wrapped, wrapped`) |
| 1000040 | 〃 | minimal `div[sense-group]` + `sense` object + glossary object |
| 2174450 | 己 | two `li[sense-group]` with `ol`, `li[forms]` last |
| 1000320 | あそこ | numbered `li[sense-group]`, `extra-info` with a multi-box wrapper, forms **table** with `colSpan` and `forms-row-senses`, 4,338-count `span[lang=ja]` "… only" header |
| 1000260 | 悪どい | two examples in one row with footnotes `[1]`/`[2]`, `li[forms]` with `ateji` header `〈…〉` |
| 1013670 | アーバン | `antonym` box |
| 1010230 | 半片 | `forms-col-senses-row` with `rowSpan: 2` |
| 1000010 | ヾ | `sense` with **no** `glossary`, only `info-gloss` |
| -1000130 | Ｎ響 | redirect with `"redirected from"` payload |
| 1000090 | ○ | `li[sense]` numbering ①…③ with a one-`li` `ol` carrying ③ |

Note on 猫: sequence 2698030 is the `ねこま` reading (archaic 猫). The everyday `ねこ` row has a
different sequence. This document records the row that the sequence id actually points at.
