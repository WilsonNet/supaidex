# Yomitan dictionary format v3 + Droid Sentence Miner importer contract

Actionable build contract for Supaidex. Two consumers must accept the archive:

- **Yomitan** (browser extension). The format is defined by its JSON schemas, not by prose.
- **Droid Sentence Miner** (DSM, Android). Its importer is a lenient, streaming reader of the same
  format with a few hard quirks.

Every Yomitan claim below is backed by a file in `yomidevs/yomitan@master` (checked 2026-12-14) or
by the live Jitendex index/archive. Every DSM claim is backed by a path in
`/Users/wilsonneto/www/droid-sentence-miner`.

## 0. Authorities

| Topic | Source |
| --- | --- |
| Packaging, CSS, conjugation, tag categories | `docs/making-yomitan-dictionaries.md` (yomidevs/yomitan) |
| `index.json` fields | `ext/data/schemas/dictionary-index-schema.json` |
| Term bank rows + structured content grammar | `ext/data/schemas/dictionary-term-bank-v3-schema.json` |
| Tag bank rows | `ext/data/schemas/dictionary-tag-bank-v3-schema.json` |
| Term meta rows | `ext/data/schemas/dictionary-term-meta-bank-v3-schema.json` |
| Bank discovery, validation, import | `ext/js/dictionary/dictionary-importer.js` |
| Field splitting, lookup indexes | `ext/js/dictionary/dictionary-database.js` |
| Revision comparison | `ext/js/dictionary/dictionary-data-util.js` |
| Japanese deinflection conditions | `ext/js/language/ja/japanese-transforms.js` |
| Condition flag matching | `ext/js/language/language-transformer.js` |
| `data` → `data-sc-*` mapping | `ext/js/display/structured-content-generator.js` |
| Per-dictionary CSS scoping | `ext/js/display/display.js` |
| Tag colors | `ext/css/display.css` |
| Image media types | `ext/js/media/media-util.js` |
| Update check | `ext/js/pages/settings/dictionary-controller.js` |
| Full-feature example dictionary | `test/data/dictionaries/valid-dictionary1/` |
| Real-world reference | <https://jitendex.org/static/yomitan.json> and the `jitendex-yomitan.zip` release (measured 2026-11-23) |

DSM sources, referenced by `path:line` below, all live under
`app/src/main/java/io/github/wilsonnet/droidsentenceminer/`:
`dict/YomitanImporter.kt`, `dict/DictArchive.kt`, `dict/DictModels.kt`, `dict/GlossaryModels.kt`,
`dict/GlossaryHtml.kt`, `dict/TermLookup.kt`, `dict/DictDatabase.kt`, `dict/DictMedia.kt`,
`dict/PitchAccent.kt`, `dict/Ipa.kt`, `dict/DictImportQueue.kt`,
`lang/ja/JapaneseDeinflector.kt`, `lang/Language.kt`,
`anki/CardMiner.kt`, `anki/AnkiModels.kt`.

---

## 1. Zip layout

### 1.1 Hard rules

1. The archive is a **plain zip**. No password, no zip64 tricks, no nested archives.
2. **`index.json` must be at the archive root**, exact lowercase name.
   - Yomitan: `_readAndValidateIndex` looks up the exact key `'index.json'`; if absent it throws
     `Dictionary index found nested in redundant directories: "…" when it must be in the archive's root directory`
     (`dictionary-importer.js`).
   - DSM: `zip.readEntryText("index.json")` first tries the exact name, then a case-insensitive full
     name match (`YomitanImporter.kt:485-489`). A nested `dict/index.json` is **not** found.
3. Every JSON file must be **UTF-8**, a **single top-level JSON array**, no BOM, no comments, no
   trailing commas. Both consumers parse with a strict JSON parser.
4. Filenames of banks are matched by regex/prefix, so media files may live in subdirectories
   (Jitendex ships its media under `jitendex/`), but banks and `index.json` must be flat.
5. Do not ship `__MACOSX/`, `.DS_Store`, or duplicate entry names.

### 1.2 Required and optional files

| File | Required | Yomitan | DSM |
| --- | --- | --- | --- |
| `index.json` | yes | required; schema-validated | required; `ImportException("Not a Yomitan dictionary: index.json is missing")` (`YomitanImporter.kt:167-169`) |
| `term_bank_<N>.json` | yes for Supaidex | optional in principle; validated if present | read if present (`YomitanImporter.kt:254-274`) |
| `tag_bank_<N>.json` | yes for Supaidex | optional | read (`YomitanImporter.kt:293-304`) |
| `styles.css` | optional | loaded at import, whole file must be non-empty | loaded at import, trimmed check `isNotBlank()` (`YomitanImporter.kt:170`) |
| `term_meta_bank_<N>.json` | optional (frequency/pitch/IPA) | optional | read (`YomitanImporter.kt:306-317`) |
| `kanji_bank_<N>.json`, `kanji_meta_bank_<N>.json` | no | optional | imported but not needed by Supaidex |
| media (images) | optional | any path inside the zip | any path inside the zip |

Yomitan's expected filenames are listed in `docs/making-yomitan-dictionaries.md` (note its typo
`kanji_meta-bank_${number}.json`; the actual regex in `dictionary-importer.js` is
`^kanji_meta_bank_(\d+)\.json$`).

### 1.3 Bank naming, discovery, ordering

Canonical names:

```
index.json
styles.css
term_bank_1.json … term_bank_N.json
tag_bank_1.json … tag_bank_N.json
term_meta_bank_1.json … term_meta_bank_N.json
```

- `<N>` is a decimal integer **without padding**. `term_bank_01.json` still matches both consumers,
  but do not rely on it.
- **Yomitan discovery**: `_getArchiveFiles` tests each zip entry against
  `/^term_bank_(\d+)\.json$/` etc. and collects matches **in zip entry order**. Yomitan does not sort
  by `N`. Numbering therefore only has documentary value for Yomitan, but see DSM below.
- **Yomitan validation**: every bank file is read twice — once for JSON-schema validation
  (`_validateFile`), then again for import (`_readFileSequence`). A schema error aborts the import
  with `Dictionary has invalid data in '<file>' …`.
- **DSM discovery**: `ZipFile.bankEntries(prefix)` keeps entries whose name `startsWith("term_bank")`
  and `endsWith(".json")`, then sorts by the **first digit group of the name**, unparsable → `0`
  (`YomitanImporter.kt:477-483`). Consequently:
  - `term_bank_10.json` sorts after `term_bank_9.json` (numeric sort, good);
  - `term_bank_notes.json` would also match and sort as `0` — never ship such a file;
  - names must be flat: `sub/term_bank_1.json` still matches the prefix test, but its rows load into
    the same dictionary; don't do it.
- **DSM imports in the sorted order**, inserts 4000 rows per transaction
  (`INSERT_CHUNK`, `YomitanImporter.kt:421-422`), and later uses a stable sort. For equal-ranking
  rows, earlier insertion wins. Recommendation: **contiguous `1..N`, one row group per headword,
  ascending bank numbers**.

### 1.4 Size budget

Measured Jitendex 2026-11-23: 219 term banks, 2 000 rows each (last bank 1 367), 437 367 rows
total, ~2–3 MB per bank uncompressed.

- Yomitan holds a complete bank in memory twice (validation text + parsed array).
- DSM streams a bank row by row (`jsonArrayItems`, `YomitanImporter.kt:491-494`) but still parses each
  row and keeps a 4 000-row chunk; the process heap is 256 MB and a `OutOfMemoryError` is caught per
  dictionary by `DictImportQueue.kt:201`.
- **Emit ≤ 2 500 rows and ≤ 5 MB per bank.** Split, never grow a single bank past ~10 MB.

---

## 2. `index.json`

### 2.1 Fields

Yomitan schema: `ext/data/schemas/dictionary-index-schema.json`.
DSM parser: `YomitanIndexParser.parse` (`YomitanImporter.kt:442-474`), model in `DictModels.kt:15-39`.

| Field | Type | Yomitan | DSM | Recommended for Supaidex |
| --- | --- | --- | --- | --- |
| `title` | string | **required**; import is refused when another installed dictionary has the same title (`dictionaryExists`) | **required** (`Missing title in index.json`); also used for replacement matching | `"Supaidex"` (stable) |
| `revision` | string | **required**; displayed and used for update checks | default `"1"`; used by update check | `"2026.12.14.0"` |
| `format` | integer `1\|2\|3` | one of `format`/`version` is required (schema `anyOf`); `format` wins over `version` | default `3`; stored; **DSM always parses v3 rows** | `3` |
| `version` | integer `1\|2\|3` | alias for `format`, copied into `version` at import | stored | omit |
| `sequenced` | boolean, default `false` | enables sequence-based grouping in `resultOutputMode: "merge"` | stored, never read | `true` |
| `author` | string | optional, shown in details | stored | `"Wilson Neto"` |
| `url` | string | optional, shown in details | stored | repository URL |
| `description` | string | optional | stored, shown in Settings | 1–3 lines, include generation date |
| `attribution` | string | optional | stored, shown in Settings | licence + source attribution |
| `sourceLanguage` | ISO 639 2–3 lowercase | metadata, shown in details | **filters lookup**: only dictionaries whose `sourceLanguage` maps to the study language are used (`TermLookup.kt:372-383`, `Language.kt:174-175`) | `"ja"` |
| `targetLanguage` | ISO 639 2–3 lowercase | metadata | stored only | `"ja"` |
| `frequencyMode` | `"occurrence-based"` or `"rank-based"` | stored, shown | stored only | omit (no frequency bank) |
| `isUpdatable` | boolean, schema `const: true` | if present and not `true`, the **import throws** `Invalid index data for updatable dictionary`; requires valid `indexUrl` and `downloadUrl` | stored; not required for DSM's own check | `true` (only with both URLs) |
| `indexUrl` | string | URL of the latest `index.json` | update check reads it from the installed zip (`RecommendedDictionaries.kt:616-636`) | stable https URL |
| `downloadUrl` | string | URL of the latest zip | used as update download URL, with fallback to the remote index's value | stable https URL |
| `tagMeta` | object | **obsolete** per schema; still merged into tags by `_addOldIndexTags` | parsed into `DictionaryIndex.tagMeta`, **never imported** | omit; use `tag_bank` |
| `minimumYomitanVersion` | string | import fails when Yomitan is older | unknown key → ignored | omit |

Two schema rules that silently break builds:

- `anyOf` requires **`format` or `version`**. Missing both → Yomitan refuses the import.
- `dependencies` requires `indexUrl` **and** `downloadUrl` whenever `isUpdatable` is present.
  `isUpdatable: false` is schema-invalid **and** makes the importer throw
  (`dictionary-importer.js`, `_createSummary`).

### 2.2 Recommended `index.json`

```json
{
  "title": "Supaidex",
  "format": 3,
  "revision": "2026.12.14.0",
  "sequenced": true,
  "author": "Wilson Neto",
  "url": "https://github.com/WilsonNet/supaidex",
  "description": "Monolingual Japanese dictionary for learners. AI-generated definitions of JMdict headwords, in the shape of Jitendex. Build 2026-12-14.",
  "attribution": "Dictionary data derived from JMdict (© Electronic Dictionary Research and Development Group, CC BY-SA 4.0) and Tatoeba example sentences (CC BY 2.0 FR). Structure derived from Jitendex (© Stephen Kraus, CC BY-SA 4.0). Definitions are AI-generated and unreviewed.",
  "sourceLanguage": "ja",
  "targetLanguage": "ja",
  "isUpdatable": true,
  "indexUrl": "https://github.com/WilsonNet/supaidex/releases/latest/download/supaidex.json",
  "downloadUrl": "https://github.com/WilsonNet/supaidex/releases/latest/download/supaidex.zip"
}
```

Notes:

- **Title stability.** DSM replaces an installed dictionary when the title matches exactly, or when
  the title with a trailing `[...]` stripped matches (`findExistingForImport`,
  `YomitanImporter.kt:388-392`, `baseDictionaryTitle` at `:425-426`). A stable title is the safest
  choice; if you adopt a dated title (`Supaidex [2026.12.14]`), never let two different products
  share the same base title.
- **Do not put `jmnedict`, `name dictionary` or `japanese names` in the title.** DSM installs such
  titles at the bottom of the dictionary order (`RecommendedDictionaries.isNameDictionary`,
  `:483-486`; `determineInitialPriority`, `:400-419`).
- **Revision format.** Use fixed-arity, zero-padded, dot-separated integers (`YYYY.MM.DD.N`).
  - Yomitan `compareRevisions` (`dictionary-data-util.js`): if both strings match `^(\d+\.)*\d+$`
    **and have the same number of segments**, compare numerically; otherwise compare raw strings
    (`"2026.9" > "2026.10"` lexicographically, so no update would be offered).
  - DSM `isNewerRevision` (`RecommendedDictionaries.kt:649-665`) compares segments numerically and
    treats any non-numeric revision as "changed"; it is tolerant but the fixed format keeps both
    consumers identical.
- **Update files.** The `indexUrl` document is a full `index.json`. Yomitan validates it against the
  index schema and reads `revision` + `downloadUrl`; DSM parses it with the same lenient parser and
  reads `revision` + `downloadUrl`.

---

## 3. `term_bank_<N>.json`

### 3.1 Row schema (format 3, exactly 8 items)

Schema: `ext/data/schemas/dictionary-term-bank-v3-schema.json` — `minItems: 8`, `maxItems: 8`,
`additionalItems: false`.
DSM mapping: `YomitanImporter.kt:254-274`; model `DictModels.kt:41-51`.

| # | Name | JSON type | Empty vs null | Yomitan | DSM |
| --- | --- | --- | --- | --- | --- |
| 0 | term (expression) | string, non-empty | `""` is schema-valid but useless | stored as `expression` | **row skipped when blank** (`:259-260`) |
| 1 | reading | string | `""` means "same as term"; Yomitan **replaces it with the term** on import (`_convertTermBankEntryV3`) | matched in lookup | stored as `""`; matching still works via `expression`; UI uses the first non-blank reading (`TermLookup.kt:40`) |
| 2 | definitionTags | string **or null** per schema | prefer `""` | split on ASCII space; `null` treated as no tags | stored; **`null` becomes the literal string `"null"`** (see 3.4) |
| 3 | rules | string | `""` = uninflected | split on ASCII space and matched against condition flags | split on `" "` **and `","`**; unknown token → mask bit 0 |
| 4 | score | number | integer | popularity/ranking | `intOrNull`; a float or string becomes `0` (`:504`) |
| 5 | glossary | array | must not be empty for Supaidex | one definition per element | raw JSON string stored; parsed at display time |
| 6 | sequence | integer | `0` allowed | grouping key in merge mode; negative values are not grouped | `longOrNull`, else `0`; part of the de-duplication key |
| 7 | termTags | string | `""` | term-level tags (forms table etc.) | stored **but never displayed** |

Do not add a 9th element: DSM ignores extras, Yomitan rejects the file.

### 3.2 Matching semantics

Both consumers build the search key from **expression and reading**:

- Yomitan: `findTermsBulk` queries indexes `['expression', 'reading']`
  (`dictionary-database.js`), so a kana surface finds an entry through its reading.
- DSM: `findHeadsByForms` runs `t.expression IN (:forms) OR t.reading IN (:forms)`
  (`DictDatabase.kt:209-217`); `queryHeadsByForms` then indexes each row under both its expression
  and its non-blank reading (`TermLookup.kt:385-398`).

Consequences for the builder:

- Matching is **exact string equality**, no case folding, no kana folding in either consumer. DSM
  only folds katakana→hiragana when it builds *display groups* (`kanaKey`, `TermLookup.kt:531-533`),
  not when it queries. Write readings as the user will type them (hiragana for Japanese words;
  katakana reading when the headword is katakana, Jitendex style).
- Neither consumer needs `expressionReverse`/`readingReverse`; DSM implements no prefix/suffix
  wildcard search at all.

### 3.3 Deinflection gate

A deinflected candidate only matches a row when the row's `rules` accept the candidate's condition
flags; see §8. `rules` is not cosmetic: an empty `rules` on a verb makes DSM accept the candidate
loosely, and an **unknown** token makes Yomitan accept every candidate.

### 3.4 Duplicate rows and `sequenced`

- Yomitan stores rows as given. Duplicates are allowed and are grouped at display time, by headword /
  term / sequence depending on `resultOutputMode`.
- DSM **collapses rows in `rankTerms`** with
  `distinctBy { "${dictId}:${expression}:${reading}:${sequence}:${definitionTags}:${glossaryKey}" }`
  (`TermLookup.kt:462-475`). For Japanese `glossaryKey` is always `""`
  (`glossaryKey`, `:477-478`; `SEPARATE_HOMOGRAPHS` is only enabled for the Wiktionary languages,
  `lang/LookupFeature.kt:51`).

Therefore, for Supaidex:

> **Emit exactly one row per `(expression, reading, sequence, definitionTags)`.** Put every sense of
> that headword into the row's `glossary` array. A second row that differs only in its glossary is
> silently dropped from DSM lookups (and from mined cards).

If you must split senses across rows, give each row a distinct `definitionTags` or `sequence`; but
note that DSM then renders the rows as separate terms inside the same entry.

Jitendex (2026-11-23) satisfies this: 437 367 rows, **zero** duplicate
`(term, reading, sequence, definitionTags)` keys.

### 3.5 Ordering and ranking

- Yomitan ranks by dictionary priority and `score` (schema: negative = rarer, positive = more
  frequent), then groups.
- DSM sorts in `rankTerms` by dictionary priority, exact expression match, case-insensitive
  expression match, exact reading match, **fewer deinflection reasons**, then `score` descending
  (`TermLookup.kt:467-474`). The sort is stable, so rows that tie keep import order.
- Row order inside a bank therefore matters only for ties; keep senses in presentation order.

### 3.6 Minimal row

```json
["読む", "よむ", "", "v5 v5m", 100, [{"type": "structured-content", "content": [{"tag": "ul", "lang": "ja", "data": {"class": "glossary", "content": "glossary"}, "content": [{"tag": "li", "content": "文字や文章を見て、その意味を理解する。"}]}]}], 1000001, ""]
```

---

## 4. Glossary format

### 4.1 Top level

`glossary` is an **array of definitions** (`dictionary-term-bank-v3-schema.json`, item 5). Each
element is one of:

| Element | Shape | Yomitan | DSM |
| --- | --- | --- | --- |
| plain definition | `"text"` | rendered as a text block | rendered inline, escaped (`GlossaryModels.kt:107-110`) |
| text object | `{"type": "text", "text": "…"}` | rendered as text | same (`GlossaryModels.kt:133-134`) |
| image object | `{"type": "image", "path": "…", "width": 350, "height": 350, …}` | media imported, rendered with preferred size | rendered as a glossary image (`GlossaryModels.kt:135-139`) |
| structured content | `{"type": "structured-content", "content": <string\|array\|node>}` | rendered as structured content | parsed and rendered as HTML (`GlossaryModels.kt:139-143`) |
| deinflection pair | `["base form", ["reason", …]]` | legacy/exported deinflection entry, shown as an inflection line | rendered as `<div class="gloss-deinflection">base form</div>` (`GlossaryHtml.kt:44-53`) |

Use structured content for every sense. DSM renders array elements **concatenated with no
separator**, unlike Yomitan which gives each definition its own block. Two bare strings
`["sense A", "sense B"]` become `sense Asense B` in DSM.

### 4.2 Structured-content node grammar

A structured content value is recursively:

```
string                      → text node (escaped)
array                       → concatenation of children
object with "tag"           → element
```

Element keys allowed by the Yomitan schema, per tag family
(`dictionary-term-bank-v3-schema.json`, `definitions.structuredContent`):

| Tag(s) | Allowed keys |
| --- | --- |
| `br` | `tag`, `data` |
| `ruby`, `rt`, `rp`, `table`, `thead`, `tbody`, `tfoot`, `tr` | `tag`, `content`, `data`, `lang` |
| `td`, `th` | `tag`, `content`, `data`, `colSpan`, `rowSpan`, `style`, `lang` |
| `span`, `div`, `ol`, `ul`, `li`, `details`, `summary` | `tag`, `content`, `data`, `style`, `title`, `open`, `lang` |
| `img` | `tag`, `path` (**required**), `data`, `width`, `height`, `title`, `alt`, `description`, `pixelated`, `imageRendering`, `appearance`, `background`, `collapsed`, `collapsible`, `verticalAlign`, `border`, `borderRadius`, `sizeUnits` |
| `a` | `tag`, `content`, `href` (**required**, pattern `^(?:https?:|\?)[\w\W]*`), `lang` |

Key rules:

- **`additionalProperties: false`** on every node. Any extra key (e.g. `class` instead of
  `data.class`, `id`, `src` on `img`) fails Yomitan's schema validation and aborts the import.
- `content` may be a **string**, a **single node object**, or an **array**; nesting is unlimited.
- `data` is an object whose **values must be strings**. It becomes `data-sc-*` attributes (§4.3).
- `style` is an object whose keys come from a fixed list (`fontStyle`, `fontWeight`, `fontSize`,
  `color`, `background`, `backgroundColor`, `textDecorationLine/Style/Color`, `borderColor/Style/
  Width`, `borderRadius`, `clipPath`, `verticalAlign`, `textAlign`, `textEmphasis`, `textShadow`,
  `margin*`, `padding*`, `wordBreak`, `whiteSpace`, `cursor`, `listStyleType`). Several have enums;
  `marginTop/Left/Right/Bottom` accept number or string. Keys are camelCase and are converted to CSS
  kebab-case.
- `lang` is an RFC 5646 tag (`"ja"`); Yomitan and DSM both emit it as the HTML `lang` attribute.
  Always set `lang="ja"` on Japanese containers (font selection in Android WebView and Anki).
- `img.width`/`img.height` are the **preferred display size**, `sizeUnits` is `"px"` or `"em"`
  (both default to px). Yomitan replaces `width`/`height` in its database with the file's real size
  and keeps the preferred size in `preferredWidth`/`preferredHeight` (`_createImageData`,
  `dictionary-importer.js`). DSM keeps the file's JSON untouched and treats `width`/`height` as the
  display size (`GlossaryModels.kt:32-77`) — so a missing dimension means "intrinsic size" in DSM,
  which can be huge. **Always give both.**
- `img` supports **no** `style` key. Borders go in `border`/`borderRadius`.
- `a.href` starting with `?` is an internal dictionary lookup in both consumers. Yomitan rewrites it
  to `search.html?…` and calls `prepareLink`; DSM's `TAP_SCRIPT` matches `a[href]`, reads
  `[?&]query=([^&]+)`, URL-decodes it and runs a recursive lookup
  (`ui/components/DefinitionComponents.kt:208-246`). **URL-encode the query**:
  `?query=%E6%97%A5%E6%9C%AC&wildcards=off`.

### 4.3 `data` → `data-sc-*` mapping

Yomitan (`_setElementDataset`, `structured-content-generator.js`):

```js
key = `sc${key[0].toUpperCase()}${key.substring(1)}`;  // class → scClass
element.dataset[key] = value;                          // → data-sc-class="…"
```

DSM (`dataAttrKey`, `GlossaryHtml.kt:307-309`):

```kotlin
key.replace(Regex("([a-z0-9])([A-Z])"), "$1-$2").lowercase().replace(Regex("[^a-z0-9_-]"), "")
// class → class, exampleSentenceA → example-sentence-a, sentence-key → sentence-key
```

Both therefore produce the same attributes for ordinary camelCase keys:

| `data` key | HTML attribute (both) |
| --- | --- |
| `class` | `data-sc-class` |
| `content` | `data-sc-content` |
| `code` | `data-sc-code` |
| `exampleSentenceA` | `data-sc-example-sentence-a` |
| `sentence-key` | DSM: `data-sc-sentence-key`; **Yomitan: dropped** (invalid `dataset` property, exception swallowed) |

This matters because dictionary CSS matches these attributes (Jitendex's `styles.css` uses
`ul[data-sc-content="sense-groups"]`, `span[data-sc-class="tag"]`, …). **Use camelCase `data` keys
only.** Never rely on a hyphenated key surviving Yomitan.

Values are HTML-attribute-escaped by DSM (`escapeAttr`); Yomitan assigns through `dataset`.

### 4.4 What DSM renders, node by node

`GlossaryHtml.renderElement` (`GlossaryHtml.kt:262-300`):

- Whitelisted tags are emitted as-is: `div span ul ol li table thead tbody tfoot tr td th b strong
  i em u s sub sup ruby rt rp small p a details summary`. `br` becomes `<br>`.
- **Any other tag becomes `<div>`** (so an invalid tag is visually wrong but does not crash).
  Yomitan, by contrast, refuses the whole dictionary at import.
- Attributes kept from the remaining node keys: `title`, `lang`, `colSpan → colspan`,
  `rowSpan → rowspan`, `href` (only for `a`, and only if it starts with `?`, `http://`, `https://`
  or `#`), `open` (only for `details`). Everything else is dropped.
- `style` is converted camelCase → kebab-case, value quotes replaced by `'`, `<`/`>` stripped.
- Text is escaped (`& < > "`), so never emit raw HTML inside a string definition.

Images (`renderImage`, `GlossaryHtml.kt:98-200`): the anchor/container/sizer/background/overlay
markup mirrors Yomitan's `createDefinitionImage`, with `data-path`, `data-has-aspect-ratio`,
`data-image-rendering`, `data-appearance`, `data-background`, `data-collapsed`, `data-collapsible`,
`data-vertical-align`, `data-size-units`, plus DSM's own `data-dictionary`. A missing image file
becomes `<span class="gloss-image-placeholder">[alt]</span>` instead of failing the import.
Collapsed images are a `<details>` (tap), not hover.

### 4.5 DSM-specific rendering differences

| Area | Yomitan | DSM |
| --- | --- | --- |
| Dictionary CSS | each dictionary's CSS is scoped with `[data-dictionary="<title>"]` (`display.js`, `_getCustomCss` + `addScopeToCss`) | appended **unscoped** to the popup document; `data-dictionary` is only on glossary image anchors (`GlossaryHtml.kt:115`) |
| Anki card CSS | Yomitan's Anki export machinery | styles are wrapped in `.yomitan-glossary { … }` and embedded (`anki/AnkiModels.kt:173-184`), capped at 20 000 chars (`anki/CardMiner.kt:121-125`) |
| Definition separators | separate blocks per definition | array elements concatenated |
| Unknown node tags | import error | rendered as `div` |
| Invalid style/data keys | import error | tolerated, emitted best-effort |
| Missing image | `Could not find image`, import ends with `importSuccess: false` | `[alt]` placeholder |
| `img` display size | real size from the file + preferred size | declared `width`/`height` as given; raster files >1600 px downscaled to WebP for display only (`dict/DictMedia.kt`, `MAX_DIMENSION`) |

### 4.6 Minimal valid glossary

```json
[
  {
    "type": "structured-content",
    "content": [
      {
        "tag": "ul",
        "lang": "ja",
        "data": {"class": "glossary", "content": "glossary"},
        "content": [
          {"tag": "li", "content": "物事の意味や内容を、頭で受けとめる。"}
        ]
      }
    ]
  }
]
```

### 4.7 Maximal valid glossary (every construct Supaidex should support)

```json
[
  {
    "type": "structured-content",
    "content": [
      {
        "tag": "ul",
        "lang": "ja",
        "data": {"content": "sense-groups"},
        "content": [
          {
            "tag": "li",
            "data": {"content": "sense-group"},
            "content": [
              {
                "tag": "span",
                "title": "五段動詞（む型）",
                "data": {"class": "tag", "code": "v5m", "content": "part-of-speech-info"},
                "content": "五段動詞"
              },
              {
                "tag": "span",
                "title": "他動詞",
                "data": {"class": "tag", "code": "vt", "content": "part-of-speech-info"},
                "content": "他動詞"
              },
              {
                "tag": "ol",
                "content": [
                  {
                    "tag": "li",
                    "style": {"listStyleType": "\"①\""},
                    "data": {"content": "sense"},
                    "content": {
                      "tag": "ul",
                      "data": {"content": "glossary"},
                      "content": [
                        {"tag": "li", "content": "文字や文章を見て、その意味を理解する。"},
                        {
                          "tag": "li",
                          "content": [
                            "特に、",
                            {"tag": "ruby", "content": ["音", {"tag": "rt", "content": "おと"}]},
                            "を出して読み上げる。"
                          ]
                        }
                      ]
                    }
                  },
                  {
                    "tag": "li",
                    "style": {"listStyleType": "\"②\""},
                    "data": {"content": "sense"},
                    "content": [
                      {
                        "tag": "ul",
                        "data": {"content": "glossary"},
                        "content": {"tag": "li", "content": "漢字を一字ずつ、その読みで声に出す。"}
                      },
                      {
                        "tag": "div",
                        "data": {"content": "extra-info"},
                        "content": {
                          "tag": "div",
                          "data": {"class": "extra-box", "content": "example-sentence"},
                          "content": [
                            {
                              "tag": "div",
                              "data": {"content": "example-sentence-a"},
                              "content": {
                                "tag": "span",
                                "lang": "ja",
                                "content": "<<<TARGET>>>"
                              }
                            },
                            {
                              "tag": "div",
                              "data": {"content": "example-sentence-b"},
                              "content": "文を声に出して読む。"
                            }
                          ]
                        }
                      },
                      {
                        "tag": "div",
                        "data": {"class": "extra-box", "content": "xref"},
                        "content": [
                          {"tag": "span", "data": {"content": "reference-label"}, "content": "参照"},
                          {
                            "tag": "a",
                            "href": "?query=%E6%9C%97%E8%AA%AD",
                            "content": "朗読"
                          }
                        ]
                      },
                      {
                        "tag": "div",
                        "data": {"class": "extra-box", "content": "antonym"},
                        "content": [
                          {"tag": "span", "data": {"content": "reference-label"}, "content": "対義語"},
                          {"tag": "a", "href": "?query=%E9%BB%99%E8%AA%AD", "content": "黙読"}
                        ]
                      }
                    ]
                  }
                ]
              },
              {
                "tag": "ul",
                "data": {"content": "forms"},
                "content": [
                  {
                    "tag": "li",
                    "data": {"content": "forms"},
                    "content": {
                      "tag": "table",
                      "content": [
                        {
                          "tag": "tr",
                          "content": [
                            {"tag": "th", "content": "読み"},
                            {"tag": "td", "data": {"class": "form-pri"}, "content": "よむ"}
                          ]
                        },
                        {
                          "tag": "tr",
                          "content": [
                            {"tag": "th", "content": "未然形"},
                            {"tag": "td", "content": "よま"}
                          ]
                        }
                      ]
                    }
                  }
                ]
              },
              {
                "tag": "details",
                "data": {"content": "image"},
                "content": [
                  {"tag": "summary", "content": "[画像]"},
                  {
                    "tag": "img",
                    "path": "img/yomu.png",
                    "width": 120,
                    "height": 120,
                    "sizeUnits": "px",
                    "alt": "「読」の筆順",
                    "title": "読の字形",
                    "description": "筆順の参考画像",
                    "pixelated": false,
                    "imageRendering": "auto",
                    "appearance": "auto",
                    "background": true,
                    "collapsed": false,
                    "collapsible": true,
                    "verticalAlign": "middle",
                    "border": "1px solid currentColor",
                    "borderRadius": "4px"
                  }
                ]
              }
            ]
          }
        ]
      }
    ]
  }
]
```

Requires a file `img/yomu.png` in the archive. `<<<TARGET>>>` is the mined word placeholder —
Jitendex wraps it in `<span data-sc-content="example-keyword">`; Supaidex should emit either the
plain word or that span.

---

## 5. `tag_bank_<N>.json`

### 5.1 Row schema (exactly 5 items)

Schema: `ext/data/schemas/dictionary-tag-bank-v3-schema.json`.
DSM mapping: `YomitanImporter.kt:293-304`; model `DictModels.kt:63-69`.

| # | Name | Type | Meaning | DSM |
| --- | --- | --- | --- | --- |
| 0 | `name` | string, non-empty | the token that appears in `definitionTags` / `termTags` | stored |
| 1 | `category` | string | tag category, drives Yomitan's color | stored; `""` = uncategorized, excluded from category lookup (`DictDatabase.kt:268-269`) |
| 2 | `order` | number | sorting order | stored, ignored |
| 3 | `notes` | string | tooltip / tag search text | stored, not shown in the popup |
| 4 | `score` | number | popularity; also used for search sorting | stored, ignored |

Categories recognised by Yomitan (`docs/making-yomitan-dictionaries.md`, colors in
`ext/css/display.css`): `name`, `expression`, `popular`, `frequent`, `archaism`, `dictionary`,
`frequency`, `partOfSpeech`, `search`, `pronunciation-dictionary`.

DSM colors only six (`GlossaryHtml.kt:365-371`): `popular`, `frequent`, `archaism`,
`partOfSpeech`, `name`, `expression`; everything else gets the neutral gray chip.

### 5.2 Linking

`definitionTags` and `termTags` are **space-separated lists of tag names**, matched exactly against
`tag_bank` rows of the same dictionary. The tag name is also the label shown to the user.

- Yomitan: `_splitField` splits on ASCII space (`dictionary-database.js`), then aggregates tag
  metadata by name; unknown names render as plain tags.
- DSM: `CardMiner` splits on ASCII space (`anki/CardMiner.kt:89`, `:399`), looks the name up in
  `tagCategories` (`TermLookup.kt:445-459`) and emits `<span class="gloss-tag" data-category=…>`.
  Unknown names render as a neutral chip.
- `termTags` are parsed and stored by DSM but **not rendered anywhere** (`grep termTags` finds only
  storage). They are still needed for Yomitan's forms table.

### 5.3 The NBSP caveat

Multi-word tag **names must use U+00A0 NO-BREAK SPACE, not U+0020**, inside the name:

```json
["priority\u00a0form", "frequent", 1, "high priority spelling or reading", 1]
```

Both consumers split tag fields on ASCII space only, so an NBSP keeps the name intact in
`tag_bank`, `definitionTags` and DSM's `tagCategories` lookup. An ASCII space turns one tag into two
unknown tags: Yomitan loses the category/notes, DSM shows two neutral chips.

This is not hypothetical: 7 of Jitendex's 8 tags contain NBSP (`priority form`, `ateji form`,
`old kanji form`, `obsolete reading`, `rarely used form`, `irregular form`, `special reading`);
only `★` has no space.

### 5.4 Supaidex tag set

Mirror Jitendex: the tag bank holds the **form/variant** tags, not parts of speech. Per-sense POS
information lives inside the glossary as
`<span data-sc-class="tag" data-sc-code="v5m" data-sc-content="part-of-speech-info">五段動詞</span>`.

```json
[
  ["★", "popular", 2, "優先して表示する項目", 2],
  ["優先表記", "frequent", 1, "この語の優先する表記・読み", 1],
  ["異形", "archaism", 0, "不規則な表記・読み", 1],
  ["旧字体", "archaism", 0, "旧字体による表記", 1],
  ["古い読み", "archaism", 0, "古い、または使われなくなった読み", 1],
  ["まれな表記", "archaism", 0, "ほとんど使われない表記", 1],
  ["当て字", "expression", 1, "当て字による読み", 0],
  ["特殊な読み", "expression", 1, "熟字訓・義訓", 0]
]
```

`index.json.tagMeta` is obsolete; keep everything here. DSM never imports `tagMeta`.

---

## 6. `term_meta_bank_<N>.json`

Schema: `ext/data/schemas/dictionary-term-meta-bank-v3-schema.json`. Exactly 3 items:
`[expression, mode, data]`; `mode ∈ {"freq","pitch","ipa"}`; DSM mapping at
`YomitanImporter.kt:306-317`.

Supaidex does not need this bank for the first release. If added later:

### 6.1 Frequency

```json
[
  ["読む", "freq", 1234],
  ["読む", "freq", {"value": 1234, "displayValue": "1,234"}],
  ["読む", "freq", {"reading": "よむ", "frequency": 1234}]
]
```

- Yomitan supports all three; `{reading, frequency}` scopes the value to one reading.
- DSM's frequency chip (`anki/AnkiModels.kt:208-224`) reads a bare primitive or
  `{value}`/`{displayValue}`; the `{reading, frequency}` wrapper is **not** unwrapped, so the chip is
  omitted. Emit the `{value, displayValue}` form.
- Set `index.json.frequencyMode` to `"rank-based"` when lower values mean more frequent.

### 6.2 Pitch

```json
[
  ["読む", "pitch", {"reading": "よむ", "pitches": [{"position": 1}]}],
  ["読む", "pitch", {"reading": "よむ", "pitches": [{"position": "HL"}]}]
]
```

`position` is a mora downstep (`0` = heiban) or an `H`/`L` string; optional `nasal`, `devoice`,
`tags`.

- Yomitan renders graphs from both forms.
- DSM parses both (`dict/PitchAccent.kt:31-40`) and draws Yomitan-compatible SVGs; `nasal`/`devoice`/
  `tags` are ignored.
- DSM matches meta rows by **expression** against every deinflected form, then filters the pitch
  graph on `expression == baseForm` (`anki/CardMiner.kt:360-367`). `reading` is required and is used
  to draw the morae.

### 6.3 IPA

```json
[
  ["読む", "ipa", {"reading": "よむ", "transcriptions": [{"ipa": "/jo.mɯ/", "tags": ["ja"]}]}]
]
```

DSM reads `transcriptions[].ipa` and `.tags` (`dict/Ipa.kt:17-38`); Yomitan groups by reading.

---

## 7. `styles.css`

### 7.1 When it loads

- **Yomitan**: at import, the whole file is read; an empty file aborts with `No styles found`
  (`_validateCss`). It is stored in the dictionary summary and, at display time, every selector is
  prefixed with `[data-dictionary="<dictionary title>"]` (`display.js`, `_getCustomCss` →
  `addScopeToCss`).
- **DSM**: at import, `zip.readEntryText("styles.css")` (exact name, then case-insensitive) is stored
  in `DictionaryEntity.styles` (`YomitanImporter.kt:170`, `DictArchive.kt:14-27`). It is appended
  **raw** after DSM's built-in CSS in the popup document (`GlossaryHtml.wrapDocument`,
  `:337-383`) and wrapped in `.yomitan-glossary { … }` for Anki cards
  (`anki/AnkiModels.kt:173-184`).

Consequences:

1. **Do not scope selectors with `[data-dictionary]`** — Yomitan adds that attribute itself; DSM
   entries never have it (only glossary image anchors do). Selectors that work in Yomitan but not DSM
   are exactly the ones that depend on it.
2. Because DSM appends every installed dictionary's stylesheet to one document, generic selectors
   (`.tag`, `li`) can leak across dictionaries. Scope by Supaidex-specific `data-sc-content` /
   `data-sc-class` values instead.
3. Because the same text is nested inside a rule for Anki, the stylesheet must be valid CSS
   **when nested**. Normal rule sets are (native CSS nesting); avoid top-level `@import`, `@charset`
   and `@namespace`.

### 7.2 How selectors match `data-sc-*`

`{"tag": "ul", "data": {"content": "sense-groups"}}` becomes
`<ul data-sc-content="sense-groups">`, so:

```css
ul[data-sc-content="sense-groups"] { list-style-type: "＊"; }
span[data-sc-class="tag"] { border-radius: 0.3em; font-weight: bold; }
span[data-sc-content="part-of-speech-info"] { background-color: #565656; color: white; }
div[data-sc-class="extra-box"] { border-left: 3px solid currentColor; padding: 0.5rem; }
div[data-sc-content="xref"] { border-color: #1A73E8; }
```

Variables DSM defines in the popup (`GlossaryHtml.wrapDocument`): `--text-color`, `--fg`,
`--background-color`, `--canvas`, `--accent`, `--font-size-no-units` (`15`),
`--gloss-image-background-color`. Yomitan defines a much larger set in `ext/css/display.css`
(`--font-size`, `--line-height`, `--headword-font-size`, tag colors, …). Use only the DSM-defined
names plus fallbacks; Jitendex's `var(--font-size-no-units, 14)` is a good pattern.

### 7.3 Recommended skeleton

```css
span[data-sc-class="tag"] {
  border-radius: 0.3em;
  font-size: 0.8em;
  font-weight: bold;
  margin-right: 0.5em;
  padding: 0.2em 0.3em;
  vertical-align: text-bottom;
  word-break: keep-all;
}
span[data-sc-content="part-of-speech-info"] { background-color: #565656; color: white; }
span[data-sc-content="misc-info"] { background-color: brown; color: white; }
span[data-sc-content="field-info"] { background-color: purple; color: white; }
ul[data-sc-content="sense-groups"] { list-style-type: "＊"; }
li[data-sc-content="sense"] { padding-left: 0.25em; }
li[data-sc-content="sense"] ul[data-sc-content="glossary"] { list-style-type: none; padding-left: 0.25em; }
div[data-sc-class="extra-box"] {
  border-style: none none none solid;
  border-width: calc(3em / var(--font-size-no-units, 14));
  border-radius: 0.4rem;
  margin: 0.5rem 0;
  padding: 0.5rem;
  width: fit-content;
}
div[data-sc-content="xref"] { border-color: #1A73E8; background-color: color-mix(in srgb, #1A73E8 5%, transparent); }
div[data-sc-content="antonym"] { border-color: brown; background-color: color-mix(in srgb, brown 5%, transparent); }
div[data-sc-content="example-sentence"] {
  border-color: var(--text-color, #333);
  background-color: color-mix(in srgb, var(--text-color, #333) 5%, transparent);
}
span[data-sc-content="example-keyword"] { font-weight: bold; text-decoration: underline; }
ul[data-sc-content="glossary"] { list-style-type: disc; }
```

---

## 8. Deinflection `rules`

### 8.1 What each consumer accepts

Yomitan's Japanese conditions (`ext/js/language/ja/japanese-transforms.js`) are:

```
v  v1  v1d  v1p  v5  v5d  v5s  v5ss  v5sp  vk  vs  vz  adj-i
-ます -ません -て -ば -く -た -ん -なさい -ゃ
```

Only conditions with `isDictionaryForm: true` are indexed for **term** rules
(`language-transformer.js`, `addDescriptor` builds `_partOfSpeechToConditionFlagsMap` from those
only). That set is exactly:

```
v1  v5  vk  vs  vz  adj-i
```

Everything else in a term's `rules` (including `v5k`, `adj-na`, `-て`, `v5d`) contributes **zero
flags**. `_getConditionFlags` maps unknown tokens to 0, and `conditionsMatch` returns true when the
definition's flags are 0 (`language-transformer.js`), so a term with only unknown rules matches
**every** deinflection candidate. No schema or importer validates rule names.

DSM's accepted tokens (`tagToMask`, `lang/ja/JapaneseDeinflector.kt:120-158`):

```
v5k v5g v5s v5t v5n v5b v5m v5r v5u v5r-i v5u-s v5k-s v5aru
v1 v1-s vk vs-i vs-s vs-c vz v4r
adj-i adj-na adj-pn
stem-ren stem-mizenkei stem-e stem-izenkei stem-a stem-ku
stem-te stem-te-verbal stem-te-defective stem-past
stem-ren-less stem-ren-less-v stem-ka stem-ke stem-adj-base
uninflectable exp n topic-condition form-volition
```

Unknown tokens are dropped (`tagToMask` `else -> FORM_NONE`) and DSM splits the string on **space
or comma** (`parseRules`, `:106-114`). Yomitan splits on space only — **never use commas**.

### 8.2 Semantics

- **Yomitan**: a term matches a candidate when `candidateFlags & termFlags != 0`, or when the term
  flags are 0. Sub-conditions are OR-ed into their parent (`v5` covers `v5d`, `v5s`, …;
  `v5s` alone is not a dictionary form and therefore yields 0).
- **DSM**: `InflectionType.termMatches` (`:100-104`): candidate conditions 0 → match; term rules 0 →
  match only when the candidate is not a bare stem; otherwise intersect. This is why an unknown or
  empty `rules` still resolves normal dictionary forms but is looser around stem-only candidates.
- **Empty `rules`** is correct for nouns, adverbs, expressions, `adj-na` (na-adjectives do not
  inflect; Jitendex gives them `""`).

### 8.3 The `v5s` trap

`v5s` means **"Godan verb, short causative (～す・さす)"** in Yomitan (a derived form, not a
dictionary form) but **"godan す-verb"** in DSM. Never emit `v5s` alone. `"v5 v5s"` is safe:
Yomitan reads `v5` (all godan), DSM reads `v5s`.

### 8.4 Recommended rule strings (JMdict POS → rules)

| POS tag | `rules` value | Yomitan sees | DSM sees |
| --- | --- | --- | --- |
| `v5k` | `v5 v5k` | v5 | V5K |
| `v5g` | `v5 v5g` | v5 | V5G |
| `v5s` | `v5 v5s` | v5 | V5S |
| `v5t` | `v5 v5t` | v5 | V5T |
| `v5n` | `v5 v5n` | v5 | V5N |
| `v5b` | `v5 v5b` | v5 | V5B |
| `v5m` | `v5 v5m` | v5 | V5M |
| `v5r` | `v5 v5r` | v5 | V5R |
| `v5u` | `v5 v5u` | v5 | V5U |
| `v5aru` | `v5 v5aru` | v5 | V5ARU |
| `v5k-s` | `v5 v5k-s` | v5 | V5KS |
| `v5r-i` | `v5 v5r-i` | v5 | V5RI |
| `v5u-s` | `v5 v5u-s` | v5 | V5US |
| `v1` | `v1` | v1 | V1 |
| `v1-s` | `v1 v1-s` | v1 | V1S |
| `vk` | `vk` | vk | VK |
| `vs-i` | `vs vs-i` | vs | VSI |
| `vs-s` | `vs vs-s` | vs | VSS |
| `vs-c` | `vs vs-c` | vs | VSC |
| `vz` | `vz` | vz | VZ |
| `v4r` | `v4r` | 0 | V4R |
| `adj-i` | `adj-i` | adj-i | ADJ_I |
| `adj-na` | `""` (or `adj-na`) | 0 | ADJ_NA |
| `adj-pn` | `""` (or `adj-pn`) | 0 | ADJ_PN |
| `v5uru`, `v-unspec`, anything else | `""` | 0 | 0 |
| noun / adverb / expression / conjunction / particle | `""` | 0 | 0 |

Do **not** emit Yomitan-internal conditions (`v`, `v5d`, `v5ss`, `-ます`, `-た`, …) and do not emit
DSM-only stems (`stem-*`) in term rules: they are meaningless in the other consumer and widen
matching.

### 8.5 Consequence of an empty `rules` string

- Yomitan: term flags 0 → the term matches **any** deinflection candidate, not only the dictionary
  form. This is what lets Jitendex's `rules: ""` nouns resolve through 学校で without being reported
  as te-forms; the term itself is unchanged, only the candidate set is wide.
- DSM: rule-less term matches candidates that carry a dictionary-form condition, but **not**
  stem-only candidates (`InflectionType.termMatches`); this fixed 学校で being read as a te-form of
  学校.
- Neither consumer breaks, but both lose precision. Emit `""` only for genuinely uninflected words.

---

## 9. Validation checklist

Run these as hard assertions in `supaidex.build`/`validate`. Every item is a failure, not a warning.

### Archive

1. The zip opens, `testzip()` returns `None`, and entry names are unique.
2. `index.json` exists at the root with that exact name; no entry is `*/index.json`.
3. Every bank name matches `^(term|tag|term_meta|kanji|kanji_meta)_bank_\d+\.json$` and lives at the
   root.
4. Term-bank numbers are exactly `1..N` (no gaps, no duplicates).
5. Every `.json` file is UTF-8 without BOM, parses with a strict JSON parser, and has a top-level
   array.
6. `styles.css`, if present, is at the root, UTF-8, non-empty, has balanced braces, and contains no
   `@import`.
7. Every image path referenced by a glossary resolves to a zip entry whose extension is one of
   `.apng .avif .bmp .gif .ico .jpeg .jpg .png .svg .tiff .webp` (Yomitan's
   `getImageMediaTypeFromFileName`; DSM additionally rasterises png/jpg/webp/bmp).

### `index.json`

8. `title` is a non-empty string and is not equal to — and does not share its `[...]`-stripped base
   with — any other dictionary Supaidex ships.
9. `revision` matches `^\d+(\.\d+){2,}$` and always has the same number of segments.
10. `format == 3` (and `version`, if present, is `3`).
11. `sequenced` is a boolean; it is `true` only if `sequence` values are meaningful.
12. `sourceLanguage == "ja"`, `targetLanguage == "ja"`.
13. If `isUpdatable` is present it is exactly `true`, and both `indexUrl` and `downloadUrl` are
    absolute `http(s)` URLs that return the current artifacts.
14. `tagMeta` is absent.
15. `frequencyMode` is absent unless a `term_meta` frequency bank exists; then it is
    `"rank-based"`.

### Term banks

16. Every row has exactly 8 elements.
17. `row[0]` is a non-empty string after trimming; `row[1]` is a string; `row[2]` is a string
    (**never `null`**, see §10.6); `row[3]` is a string; `row[4]` is an integer; `row[5]` is an
    array with at least one element; `row[6]` is an integer; `row[7]` is a string.
18. No two rows share `(row[0], row[1], row[6], row[2])`.
19. Every token of `row[2]` and `row[7]` exists as a `tag_bank` name in the same dictionary.
20. Every token of `row[3]` is in the union allowed by **both** consumers (table in §8.4); the
    string contains spaces only, no commas.
21. Inflected POS rows have non-empty `rules`; uninflected rows have `""`.
22. `row[6]` is stable per headword group: variants of one JMdict entry share it; unrelated words do
    not. Negative values only for redirects/form rows.
23. Bank files have ≤ 2 500 rows and ≤ 5 MB; a single glossary JSON string is < 100 KB.

### Glossary

24. Every `{"type": ...}` object has a known `type` (`text`, `image`, `structured-content`).
25. Every structured-content node has `tag`, and its key set is exactly one of the allowed sets in
    §4.2.
26. Every `data` object has string keys and **string values only**.
27. Every `style` object uses only schema keys and schema enum values.
28. `img` nodes have `path`, and every raster image has both `width` and `height` (preferred display
    size) plus `alt`.
29. `a` nodes have `href` starting with `?` (internal) or `http(s)://`; internal queries are
    URL-encoded and contain `query=`.
30. No definition is an empty string; no glossary array is empty.
31. Every Japanese container carries `lang="ja"`; furigana uses `ruby`/`rt` (with `rp` optional),
    never parentheses or `|`.
32. No raw HTML inside text strings (`<`, `>`, `&` are escaped by both consumers; a string
    containing `<span>` shows literally).

### Tag bank and meta

33. Every tag row has exactly 5 elements; `name` is non-empty and unique within the dictionary;
    `category` is one of the Yomitan categories or `""`; `order` and `score` are numbers; `notes` is
    a string.
34. No tag **name** contains U+0020; multi-word names use U+00A0.
35. Every `term_meta` row has exactly 3 elements; `mode ∈ {"freq","pitch","ipa"}`; its `expression`
    exists in a term bank; `pitch` data has `reading` + `pitches`; `ipa` data has `transcriptions`.

### Cross-consumer smoke test

36. Import the zip in Yomitan; the dictionary details report `Import Success: true`.
37. Import the zip in DSM (Settings → Dictionaries → Import); `/state` shows the dictionary with a
    non-zero term count.
38. Look up three headwords in DSM: a godan verb in て-form, an ichidan verb in ます-form, and an
    i-adjective in く-form. The popup shows the dictionary form and this dictionary's glossary.
39. Tap an internal `?query=` link in the glossary and confirm it opens a new lookup.
40. Mine one card and confirm the glossary HTML, furigana, images and tag chips render.

---

## 10. Known pitfalls

### 10.1 Bank size and memory

Yomitan parses each bank twice, entirely in memory; DSM streams but allocates one `JsonElement` per
row and keeps 4 000-row insert chunks on a 256 MB heap, with per-dictionary `OutOfMemoryError`
recovery (`DictImportQueue.kt:201`). Keep banks at Jitendex scale (2 000 rows, 2–3 MB) rather than
testing the limits.

### 10.2 SQL argument limit (`999`)

DSM binds a lookup's search forms twice (`expression IN (…) OR reading IN (…)`), so it chunks at
`TERM_CHUNK = 450` (`TermLookup.kt:503-508`); term ids chunk at `DB_CHUNK = 800` (`:504`). This is
transparent for a well-formed dictionary. It becomes visible when a dictionary repeats the same
headword in thousands of rows: every tap then matches and ranks that many rows. One row per
`(expression, reading, sequence, definitionTags)` avoids it.

### 10.3 `data` vs `data-sc-*`

- Yomitan writes `data` through `element.dataset`, so keys must be valid dataset property names.
  Hyphenated keys are dropped after a caught `DOMException`.
- DSM kebab-cases camelCase and keeps `[a-z0-9_-]`, so it emits `data-sc-sentence-key` where Yomitan
  drops the key.
- Values must be strings for Yomitan; numbers fail schema validation. DSM coerces them, which hides
  the bug locally.
- `data` on `a` and on `img` is not part of Yomitan's supported key set (`a` has no `data` key at
  all; `img.data` is accepted by the schema but discarded by `_createImageData`). Do not use it.

### 10.4 Language sniffing vs `sourceLanguage`

- Both consumers treat `sourceLanguage` as metadata; DSM additionally uses it to decide which
  dictionaries answer lookups (`TermLookup.kt:372-383`). `Languages.codeOfDictionary` lowercases
  and takes the part before `-`, defaulting to `"ja"` when the field is null.
- If `sourceLanguage` is missing, DSM sniffs the first of `term_bank`, `term_meta_bank`,
  `kanji_bank` in zip order: the first 16 384 characters; ≥ 20 kana/kanji → `"ja"`, else ≥ 200 Latin
  letters → `"en"`, else `null` → treated as Japanese
  (`YomitanImporter.kt:372-381`, `languageOfSample`, `:434-439`).
- A monolingual Japanese dictionary therefore works without the field, but **set `"ja"`**: sniffing
  is a guess based on the first bank, and the string is part of the public contract.

### 10.5 Unsupported nodes

- Yomitan rejects the entire dictionary when a structured-content node uses an unknown tag, an extra
  key, an invalid style key/value, or a non-string `data` value.
- DSM degrades: unknown tag → `<div>`; unknown style key → emitted kebab-cased; unknown attribute →
  dropped. A dictionary can therefore look fine in DSM and fail to import in Yomitan.
- Treat the schema as the source of truth; DSM's tolerance is not permission.

### 10.6 `definitionTags: null`

The Yomitan schema allows `definitionTags: null` and Yomitan treats it as no tags. DSM's `str()`
helper returns `element.contentOrNull ?: element.content`; for a JSON `null` primitive
`contentOrNull` is null and `content` is the literal `"null"` (`YomitanImporter.kt:496-502`), so the
row gets a tag named `null`. Always write `""`.

The same helper affects `reading`, `termTags` and `notes`: use strings, never `null`.

### 10.7 Duplicate rows are silently dropped by DSM

`rankTerms` de-duplicates on `(dictId, expression, reading, sequence, definitionTags, glossary)`
where the glossary part is empty for Japanese (`TermLookup.kt:466-478`). Split senses across rows
and only the first survives in DSM's popup and card. One row per key, all senses in the glossary
array.

### 10.8 `sequenced` and `sequence`

- Yomitan uses `sequence` only in `resultOutputMode: "merge"`: entries of the main dictionary with
  `sequence >= 0` are grouped, and related entries are fetched by sequence
  (`ext/js/language/translator.js`, `_getRelatedDictionaryEntries`). Negative sequences are never
  grouped.
- DSM stores `sequenced` and never reads it; `sequence` only enters the dedup key and is exposed on
  `TermResult`.
- Use the source `ent_seq` (or a stable hash of it) so Yomitan can group variants; keep redirect rows
  negative or unique.

### 10.9 Definition-tag tokens must be exact tag names

`definitionTags` is not a free-form display string. A token that has no `tag_bank` row loses its
category and notes in Yomitan and its color in DSM. Multi-word names must use NBSP (§5.3).

### 10.10 Title, replacement and ranking

- DSM replaces by exact title (case-insensitive) **or by `[...]`-stripped base title**
  (`findExistingForImport`, `YomitanImporter.kt:388-426`).
- Titles containing `jmnedict`, `name dictionary` or `japanese names` are installed at the end of the
  priority list (`RecommendedDictionaries.kt:483-486`).
- Yomitan refuses an import whose title is already installed; its update flow deletes the old title
  first (`dictionary-controller.js`, `_deleteDictionary` then `importDictionaryFromUrl`), so a dated
  title is fine but a stable title is simpler.

### 10.11 Revision comparison

Both consumers accept `2026.12.14.0`. Yomitan falls back to lexicographic comparison when segment
counts differ (`"2026.9" > "2026.10"`), which silently suppresses updates; DSM compares
segment-wise numerically. Zero-pad every segment and keep the arity fixed.

### 10.12 CSS scoping and card wrapping

- Yomitan injects `[data-dictionary="<title>"]` around every selector; DSM does not provide that
  attribute. Do not write it yourself.
- DSM appends all dictionaries' styles to one popup document (collisions possible) and wraps the
  same stylesheet in `.yomitan-glossary { … }` for cards. Keep selectors specific via `data-sc-*`,
  and keep the file valid under nesting.
- DSM's card builder truncates dictionary CSS at 20 000 characters (`anki/CardMiner.kt:124`).

### 10.13 Images

- Yomitan raises `Could not find image` / `Could not determine media type for image`, stops importing
  the remaining banks and reports `importSuccess: false`; DSM shows an `[alt]` placeholder. Validate
  paths in the build.
- Yomitan measures the real image and stores `preferredWidth`/`preferredHeight`; DSM uses the
  declared `width`/`height` as-is and only downscales rasters larger than 1 600 px for display.
  Always declare both dimensions.
- Files above 1 600 px are converted to WebP in DSM's cache (display only); the zip keeps the
  original.

### 10.14 `termTags` and `tagMeta` are invisible in DSM

DSM stores `termTags` and never renders it; `index.json.tagMeta` is parsed but never imported.
Everything the user must see has to come from `definitionTags` or from the glossary HTML.

### 10.15 Empty rows and blank headwords

DSM skips a term row whose `expression` is blank (`YomitanImporter.kt:259-260`), and skips a
`term_meta` row with a blank expression (`:309`). Yomitan accepts blank expressions. A blank row
would therefore pass Yomitan and vanish in DSM — validate `strip()` is non-empty.

### 10.16 Legacy format 1/2 is not supported by DSM

DSM's header says "format 3 and legacy", but the importer always reads v3 rows
(`importTerms` destructures 8 positions). Yomitan dispatches to the v1 schema when
`index.version === 1` (`_getDataBankSchemas`). Supaidex must keep `format: 3`.

---

## 11. Yomitan vs DSM difference matrix

| Behaviour | Yomitan | DSM | Action for Supaidex |
| --- | --- | --- | --- |
| Bank ordering | zip entry order | numeric sort of the first digit group | contiguous numbered banks |
| Format 1/2 | supported | not supported | format 3 only |
| `index.json` location | root only | root only | root |
| `index.json` case | exact | exact, then case-insensitive | exact lowercase |
| Missing `revision` | import error | `"1"` | always set |
| Missing `format`/`version` | import error | defaults 3 | always set `format: 3` |
| `isUpdatable: false` | import error | accepted | omit or `true` |
| `tagMeta` | merged into tags | parsed, ignored | omit |
| `definitionTags: null` | no tags | literal tag `"null"` | `""` |
| `reading: ""` | replaced by `expression` | kept; matching uses expression | `""` or explicit reading |
| Duplicate `(term, reading, sequence, definitionTags)` | kept, grouped for display | collapsed, first wins | one row per key |
| `rules` unknown token | flags 0 → matches everything | mask 0 → matches dictionary forms | use §8.4 table |
| `rules` comma | not split | split | spaces only |
| `v5s` meaning | short causative condition | godan す-verb | always pair with `v5` |
| Prefix/suffix search | supported (reverse indexes) | not supported | none needed |
| `sequence` | merge grouping | dedup key only | stable per headword group |
| `sequenced` | enables merge grouping | ignored | `true` if sequences are real |
| Bank schema validation | whole import aborts | none (lenient) | validate against the schema in the build |
| Unknown node tag | import error | rendered as `div` | schema-valid tags only |
| Non-string `data` value | import error | coerced | strings only |
| Missing image | import error, `importSuccess: false` | `[alt]` placeholder | validate paths |
| Image display size | real size + preferred | declared `width`/`height` | always declare both |
| CSS scoping | `[data-dictionary]` injected | not injected; all styles merged | rely on `data-sc-*` |
| Card CSS | Yomitan's Anki machinery | wrapped in `.yomitan-glossary { … }` | nesting-safe CSS |
| Definition separators | separate blocks | concatenated | wrap every sense |
| `termTags` display | shown (forms, headword) | ignored | don't rely on it |
| `tagMeta` display | merged | ignored | use `tag_bank` |
| Language filter | none (metadata only) | lookup filtered by `sourceLanguage` | `"ja"` |
| Update comparison | numeric if equal arity, else lexicographic | numeric per segment | fixed-arity numeric revision |
| Duplicate title | skipped (`already imported`) | replaced, priority/enabled preserved | unique title |
