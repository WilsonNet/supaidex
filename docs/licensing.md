# Licensing, attribution and compliance

**Status:** compliance reading, not legal advice. This document records what the upstream
licences say and how AgentDex reads them. It is not a substitute for advice from a lawyer
in your jurisdiction.

**Verified:** 2026-12-14 against Jitendex `2026.11.23.0`, the current EDRDG licence page,
Tatoeba's terms and exports, and Yomitan's `master` branch.

**Scope:** the dictionary data distributed as a Yomitan zip, the Python build code, and the
upstream components those depend on.

**Reading convention:** "must" below is shorthand for "the licence terms, read
conservatively, require". It is a compliance reading, not a court ruling. Where the law is
unsettled (AI authorship, database rights, the exact boundary of a derivative work), the
document says so.

---

## 1. Bottom line

| Part | License | Notes |
| --- | --- | --- |
| AgentDex dictionary data | **CC BY-SA 4.0** | Recommended and used. The port is an adaptation of Jitendex, so share-alike applies. |
| AgentDex build code | **MIT** | Original Python code; no Jitendex or Yomitan code is copied. Data tables embedded in the code (tag labels, localized reference labels) are derived from Jitendex/JMdict and are CC BY-SA 4.0; see 7.8. |
| Jitendex dictionary files | **CC BY-SA 4.0** | © Stephen Kraus 2023–2026. |
| Jitendex build code | **AGPL-3.0-or-later** | Not used by AgentDex. |
| JMdict / EDRDG data | **CC BY-SA 4.0 plus EDRDG conditions** | Reached through Jitendex. |
| Tatoeba sentences | **CC BY 2.0 FR** | Per-sentence attribution; a few Japanese sentences are CC0. |
| Yomitan application | **GPL-3.0-or-later** | Does not reach a separate dictionary file. |

**The data cannot be relicensed as MIT, proprietary, CC0 or GPL-2.0.** It can be distributed
under CC BY-SA 4.0 (recommended) or under a licence Creative Commons has declared a
**BY-SA Compatible License**. GPL-3.0 is one of those, one-way only. That option exists, but
AgentDex should not use it as its primary data licence. See section 8.

**The port is an adaptation.** Replacing the English definitions with Japanese does not
remove the copied expression, the copied example sentences or the copied selection and
arrangement. The Japanese definitions are themselves translations/paraphrases of Jitendex's
English glosses. The conservative and correct reading is that the output is Adapted Material
under CC BY-SA 4.0. See section 7.

---

## 2. Components and exact licences

`LICENSE-CODE` (MIT) covers the build code and its associated documentation. It does not
relicense the dictionary data or the third-party notices in `NOTICE.md`; those remain under
the terms described here.

### 2.1 Jitendex

Primary sources:

- Jitendex Legal page: <https://jitendex.org/pages/legal.html>
- Jitendex repository: <https://github.com/Jitendex/Jitendex>
- Published Yomitan zip used by AgentDex:
  <https://github.com/stephenmk/stephenmk.github.io/releases/tag/2026.11.23.0>
  (pinned in `data/source.lock.json`)
- `index.json` inside that zip (the authoritative notice for the dictionary files)

The Legal page says:

> You are free to use, modify, and redistribute Jitendex files under the terms of the
> Creative Commons Attribution-ShareAlike License (V4.0).

The published `index.json` says:

> © CC BY-SA 4.0 Stephen Kraus 2023-2026
>
> You are free to use, modify, and redistribute Jitendex files under the terms of the
> Creative Commons Attribution-ShareAlike License (V4.0)
>
> Jitendex includes material from several copyrighted sources in compliance with the terms
> and conditions of those projects.
>
> • JMdict (EDICT, etc.) dictionary data is provided by the Electronic Dictionaries
> Research Group. Visit edrdg.org for more information.
> • Example sentences (Japanese and English) are provided by Tatoeba
> (https://tatoeba.org/). This data is licensed CC BY 2.0 FR.

**Code vs data.** The repository's current default branch (`dotnet`) has `COPYING` =
GNU Affero General Public License v3.0, and its source files carry
`SPDX-License-Identifier: AGPL-3.0-or-later`. That is the licence for Jitendex's build code,
not for the published dictionary files. The dictionary files are CC BY-SA 4.0. AgentDex
does not copy Jitendex code, so the AGPL does not apply to AgentDex. Do not copy C# files
from that repository into this MIT-licensed codebase; if you ever do, the copied files are
AGPL-3.0-or-later and the repository notices must change.

**What AgentDex copies.** Term keys, readings, part-of-speech tags, deinflection rules,
sense structure, sense order, notes, cross-references, antonyms, variant/forms tables,
example sentences, source IDs and per-entry source links. It replaces the English
definitions and the English example translations with Japanese text. That is an adaptation
of the Jitendex files, not a new independent dictionary.

### 2.2 JMdict / EDRDG

Primary sources:

- EDRDG General Dictionary Licence Statement:
  <https://www.edrdg.org/edrdg/licence.html>
- EDRDG sample acknowledgements: <https://www.edrdg.org/edrdg/sample.html>
- JMdict project: <https://www.edrdg.org/wiki/index.php/JMdict-EDICT_Dictionary_Project>

The licence statement applies to JMdict and the other EDRDG files. It says:

> The dictionary files are made available under a Creative Commons
> Attribution-ShareAlike Licence (V4.0).

It also imposes conditions that go beyond the plain CC BY-SA 4.0 text:

> in the case of a software package, WWW server, smartphone app, etc. which uses the files
> or incorporates data from the files, you must:
>
> - acknowledge the usage and source of the files in the documentation, publicity
>   material, WWW site of the package/server, etc.;
> - provide copies of the documentation and licence files (in the case of software
>   packages). Where the application packaging does not provide for the inclusion of such
>   files ... it is sufficient to provide links ...;
> - provide links to either local copies of the documentation and licence files or to the
>   locations of the files at Monash University or at the EDRDG site.

> If a WWW server is providing a dictionary function or an on-screen display of words from
> the files, the acknowledgement must be made on each screen display, e.g. in the form of a
> message at the foot of the screen or page. If, however, material from the files is mixed
> with information from other sources, it is sufficient to provide a general
> acknowledgement of the sources as described above.

> For smartphone and tablet apps, acknowledgement must be made, e.g. on a separate screen
> accessed from a menu, such as one labelled "About", "Sources", etc. It is not sufficient
> just to mention it on a start-up/launch page of the app.

> If a software package, WWW server, smartphone app, etc. uses the files or incorporates
> data from the files, there must be a procedure for regular updating of the data from the
> most recent versions available. ... Failure to keep the versions up-to-date is a
> violation of the licence to use the data.

> Note that in all cases, the addition of material to the files or to extracts from the
> files does not remove or in any way diminish the Group's copyright over the files. Users
> of material from the files must **NOT** claim copyright over that material.

> ... provided the conditions above are met, there is **NO** restriction placed on
> commercial use of the files. The files can be bundled with software and sold for whatever
> the developer wants to charge. Software using these files does not have to be under any
> form of open-source licence.

Copyright is held by James William Breen and the Electronic Dictionary Research and
Development Group. The EDRDG notice should say that, not only "EDRDG".

**Implications for AgentDex:**

- The index attribution, `NOTICE.md` and every entry footer that uses JMdict data must
  credit JMdict/EDRDG and link to the licence. A general "Sources" screen in a downstream
  app is also required; a startup splash alone is not enough.
- AgentDex must not claim copyright over JMdict material. It can claim copyright over its
  own compilation and contributions.
- For apps and services that use the data, EDRDG requires an update procedure. AgentDex
  documents a refresh path as the conservative reading and to make downstream compliance
  easier. `agentdex.source` already pins and can refresh a Jitendex release; that is the
  update path, because JMdict reaches AgentDex through Jitendex. Record the pinned release
  in the zip notice and keep the refresh command in the README.
- Commercial use is allowed. MIT code is allowed. No open-source obligation is imposed on
  downstream software by EDRDG.

### 2.3 Tatoeba

Primary sources:

- Tatoeba terms of use: <https://tatoeba.org/en/terms_of_use>
- Tatoeba downloads and export formats: <https://tatoeba.org/en/downloads>
- CC BY 2.0 FR deed (English): <https://creativecommons.org/licenses/by/2.0/fr/deed.en>
- CC BY 2.0 FR legal code (French): <https://creativecommons.org/licenses/by/2.0/fr/legalcode.fr>
- Example sentence: <https://tatoeba.org/en/sentences/show/162365>
- API example: <https://tatoeba.org/en/api_v0/sentence/162365>

Tatoeba's terms say:

> Tatoeba's technical infrastructure uses the default Creative Commons Attribution 2.0
> France license (CC-BY 2.0 FR) for the use of textual sentences.

> ... in the case of a CC-BY license, it is your responsibility to quote the author of the
> sentence.

The CC BY 2.0 FR legal code requires the reuser to communicate the name (or pseudonym) of
the Original Author if supplied, the title if supplied, and the URI if supplied; for a
derivative work it also requires an indication of how the work was used (for example,
"Japanese paraphrase based on the Tatoeba sentence"). A link alone does not literally
"quote the author", even though the linked sentence page displays the author.

The same clause allows a derivative of CC BY 2.0 FR material to be distributed under a
later version with the same License Elements, or a Creative Commons iCommons licence with
the same elements; its own example is "Attribution - Partage dans les Mêmes Conditions 2.0
Japon" (BY-SA 2.0 Japan). That is why Tatoeba's CC BY 2.0 FR sentences can sit inside a
CC BY-SA 4.0 adaptation, provided the attribution is kept. This is a compatibility reading,
not a statement that every Tatoeba sentence is CC BY 2.0 FR; check the per-sentence licence.

Tatoeba's downloads page adds:

> Many of the Japanese and English sentences are from the Tanaka Corpus, which belongs to
> the public domain.
>
> These files are released under CC BY 2.0 FR.
>
> A part of our sentences are also available under CC0 1.0.

**Per-sentence data available:**

- `jpn_sentences_detailed.tsv.bz2` — columns: sentence id, language, text, username,
  date added, date modified. URL:
  <https://downloads.tatoeba.org/exports/per_language/jpn/jpn_sentences_detailed.tsv.bz2>
- `jpn_sentences_CC0.tsv.bz2` — the small CC0 subset. At the time of writing, only two
  Japanese sentences are in it.
- The API returns a per-sentence `license` and `user.username`:
  `https://tatoeba.org/en/api_v0/sentence/<id>`. Example 162365 returns
  `"license": "CC BY 2.0 FR"` and `"user": null` because the author was deleted.

**Implications for AgentDex:**

- Keep the sentence ID and the sentence link for every Tatoeba example.
- Add the author name where Tatoeba supplies it. If the author is deleted (`\N` in the
  export or `user: null` in the API), say "Tatoeba contributor (author deleted)" and keep
  the sentence link.
- Mark CC0 sentences as CC0; they do not require attribution, but the link is still useful.
- The Japanese paraphrase of the English translation is itself an adaptation of a Tatoeba
  sentence. Say so; do not present it as an original example.
- If a sentence is under a licence other than CC BY 2.0 FR or CC0 (the API exposes it),
  do not include it in a CC BY-SA 4.0 dataset unless that licence is compatible.
- Keep sentence IDs so a sentence can be removed if Tatoeba deletes it or a contributor
  asks for removal. CC licences are irrevocable, but a takedown process is still good
  practice.

**Current gap:** Jitendex stores only the Japanese sentence ID and a `Tatoeba` link in the
entry footer. It does not store the author name or the per-sentence licence. AgentDex
currently inherits that gap. The build should enrich each `example-sentence` block with
`source-author` and `source-license`, or carry a `credits.json` inside the zip mapping
sentence IDs to authors and licences. Section 5.4 gives the display format.

The `source` in Jitendex's example block is the Japanese sentence ID. The English
translation has its own Tatoeba ID; the nested `translations` objects give that ID and
text, and querying the ID with the API gives its author and licence. Because the Japanese
paraphrase is based on the English text, the strict reading credits the English author too.
If the build only carries the Japanese ID, keep the Japanese sentence link (the page shows
the translation and its author) and consider adding the English ID/author for the
paraphrase. This is a refinement, not a blocker for Tanaka Corpus sentences or sentences
where the same contributor wrote both sides.

### 2.4 Yomitan

Primary sources:

- Yomitan repository: <https://github.com/yomidevs/yomitan>
- Yomitan licence: <https://github.com/yomidevs/yomitan/blob/master/LICENSE>
- Dictionary format documentation:
  <https://github.com/yomidevs/yomitan/blob/master/docs/making-yomitan-dictionaries.md>
- Dictionary schemas:
  <https://github.com/yomidevs/yomitan/tree/master/ext/data/schemas>
- Yomitan's recommended dictionaries:
  <https://github.com/yomidevs/yomitan/blob/master/ext/data/recommended-dictionaries.json>

Yomitan's `package.json` declares `GPL-3.0-or-later`; the repository `LICENSE` is the
GNU GPL v3 text. The application is free software.

**Does the GPL reach the dictionary?** No, on the ordinary reading. A Yomitan dictionary is
separate data that the application reads, not code linked into the application. The GNU GPL
FAQ says:

> The output of a program is not, in general, covered by the copyright on the code of the
> program. So the license of the code of the program does not apply to the output ...

That FAQ entry is about program output, not input files, but the underlying principle is
the same: the GPL on Yomitan covers Yomitan's code, not every file it can open. The
dictionary is also usable by other readers (Jitendex itself ships MDict and Yomitan
formats; Droid Sentence Miner reads the same format), which supports treating it as an
independent work rather than a derivative of Yomitan. Yomitan's own recommended-dictionary
list includes Jitendex (CC BY-SA 4.0) and KANJIDIC (CC BY-SA), which is strong practical
evidence that CC-licensed dictionary data is normal in this ecosystem.

**What not to copy:**

- Do not vendor Yomitan's `ext/data/schemas/*.json` files into this repository. Those files
  are part of the GPL-covered codebase.
- Do not copy Yomitan JavaScript, CSS or build scripts into AgentDex.
- Do not copy Jitendex's `styles.css` without keeping its CC BY-SA 4.0 provenance. It is
  part of the Jitendex data distribution. If AgentDex ships a modified copy, add a header
  comment saying it is derived from Jitendex and licensed CC BY-SA 4.0.
- The dictionary format itself is a functional data format. Field names such as `title`,
  `revision`, `term_bank_1.json` and the array positions are functional requirements, not
  protectable expression. Writing a file that conforms to the format does not copy the
  schema's expression. Do not copy the schema text itself.

**Yomitan update fields:** do not copy Jitendex's `indexUrl` or `downloadUrl` into
AgentDex's `index.json`. If `isUpdatable` is true and those fields point at Jitendex,
Yomitan will offer a Jitendex update over AgentDex. Leave `isUpdatable` absent unless
AgentDex publishes its own update index with valid `indexUrl`/`downloadUrl`. Do **not** set
it to `false`: Yomitan's importer treats a boolean `isUpdatable` as an updatable
dictionary and throws `Invalid index data for updatable dictionary` when it is false or the
URLs are invalid.

### 2.5 Jitendex's third-party material

Jitendex's Legal page names these additional sources:

> Example pronunciation audio is provided by the Kanji alive project under a Creative
> Commons Attribution 4.0 International License.
>
> Positional information for the furigana displayed in headwords is provided by the
> JmdictFurigana project. This data is distributed under a Creative Commons
> Attribution-ShareAlike License.

- **JmdictFurigana**: <https://github.com/Doublevil/JmdictFurigana>. The README says the
  resource is distributed under the same licence as JMdict (CC BY-SA). If AgentDex keeps
  Jitendex's ruby/furigana positioning, credit JmdictFurigana.
- **Kanji alive audio**: CC BY 4.0. AgentDex does not include pronunciation audio. If that
  changes, keep the Kanji alive attribution and the per-file licence.
- **Graphics**: the Jitendex Yomitan zip contains `jitendex/graphics/*.avif` and per-entry
  `graphic` blocks with a `graphic-attribution` link to Wikimedia Commons. Example: the
  entry for 馬酔木 carries an image by Stan Shebs, CC BY-SA 3.0. If AgentDex copies those
  images, it must preserve the attribution and comply with each image's licence. If it
  keeps the `graphic` HTML but not the image files, the popup shows a broken image. Decide
  explicitly: copy the files and the attribution, or strip the `graphic` blocks.
- **HanaMinA SVGs**: `jitendex/HanaMinA/*.svg` with `jitendex/HanaMinA/LICENSE`. They have
  their own licence. Do not copy them unless the term HTML needs them and the licence file
  travels with them.

At the time of this review, the AgentDex build reads term banks, `index.json` and
`styles.css`, and writes a localized `tag_bank_1.json`; it does not copy graphics, audio
or HanaMinA files. Because
`transform.py` deep-copies the Jitendex glossary, `graphic` blocks and their
`graphic-attribution` survive, but the image files are not in the zip. Any entry with an
image will reference a missing file. Either copy the images and keep the attribution, or
strip the `graphic` blocks. See 8.4.

---

## 3. Is the port a derivative work?

**Compliance reading: yes.** This is not a close call for the example sentences, and the
compilation as a whole is also an adaptation.

### 3.1 The copied expression

The port copies:

- the selected headwords, readings, part-of-speech tags and deinflection rules (the
  pipeline can cover the whole dictionary; the seed is a subset),
- the sense grouping, sense order, notes, cross-references and antonyms,
- the variant/forms tables and their priority markers,
- the example sentences, their IDs and their structural placement,
- the overall selection and arrangement of the dictionary.

Individual facts such as a reading or a part of speech are not copyrightable on their own,
and some very short glosses may not be either. The conclusion does not depend on those
items. The selection and arrangement of a large dictionary is a compilation; in many
jurisdictions a database right applies independently of copyright in the individual
entries; and the example sentences are plainly protected text (except the public-domain
Tanaka Corpus subset). Copying all of this is copying a substantial part of Jitendex.

### 3.2 Translations are adaptations

A translation is a classic adaptation. The Berne Convention, Article 8, gives authors the
exclusive right of translation; Article 2(3) protects translations as original works
"without prejudice to the copyright in the original work". The same logic applies to a
close paraphrase that follows the source's sense structure and wording.

AgentDex's Japanese definitions are generated from Jitendex's English glosses. Even if the
model paraphrases rather than translates word for word, the definitions follow the source
sense by sense. They are adaptations of the English glosses, not independent creations.
The Japanese example paraphrases are adaptations of the English Tatoeba translations and,
where the Japanese sentence is kept, reproductions of the Japanese Tatoeba sentence.

### 3.3 The AI does not remove the obligation

AI generation affects authorship of the new text; it does not affect the copyright in the
source. The output is a mixture:

- **Upstream material**: Jitendex glosses and structure, JMdict data, Tatoeba sentences,
  furigana positioning, possibly images. These remain under their upstream licences.
- **AgentDex contributions**: the Japanese definitions, notes, paraphrases and the new
  compilation. These are licensed CC BY-SA 4.0 by the project.

In the United States, purely AI-generated text may lack human authorship and therefore may
not be independently copyrightable. In other jurisdictions the position differs. That
uncertainty does not free the *compilation* or the *upstream material* from CC BY-SA. The
safe statement is: "CC BY-SA 4.0 applies to the compilation and to the extent of the
project's rights in the generated text; upstream material remains under its own notices."

Do not describe the AI text as "original text, not copied from a published dictionary" in
a way that suggests it is independent of Jitendex. It is derivative of Jitendex by design.

### 3.4 Conclusion

The dictionary data is Adapted Material. It must be distributed under CC BY-SA 4.0 or a
BY-SA Compatible License, with attribution to Jitendex, JMdict/EDRDG and Tatoeba, an
indication of changes, and the licence notice. The build code can remain MIT because it is
a separate work and does not copy Jitendex or Yomitan code.

---

## 4. Can the data be GPL-3.0?

**Short answer:** it can be distributed under GPL-3.0 only because CC BY-SA 4.0 declares
GPLv3 a **BY-SA Compatible License**, one-way. It is not a free choice to relicense the
data; the upstream material remains CC BY-SA 4.0, and the GPLv3 route is awkward for data.
**Recommendation: keep the data under CC BY-SA 4.0. Do not use GPL-3.0 as the primary data
licence.**

### 4.1 The one-way compatibility rule

CC BY-SA 4.0, section 3(b)(1), says:

> The Adapter's License You apply must be a Creative Commons license with the same License
> Elements, this version or later, or a BY-SA Compatible License.

Creative Commons' compatible-licences page says:

> GPLv3: The GNU General Public License version 3 was declared a "BY-SA–Compatible License"
> for version 4.0 on 8 October 2015. Note that compatibility with the GPLv3 is one-way
> only, which means you may license your contributions to adaptations of BY-SA 4.0
> materials under GPLv3, but you may not license your contributions to adaptations of
> GPLv3 projects under BY-SA 4.0.

The CC FAQ adds that this mechanism is "designed for situations in which content is
integrated into software code in a way that makes it difficult or impossible to distinguish
the two."

So:

- You **may** license AgentDex's contributions to the adaptation under GPL-3.0, and
  distribute the adaptation under GPL-3.0, provided the CC BY-SA attribution and notice
  conditions for the upstream material are met. GPLv3 compatibility satisfies CC BY-SA
  4.0's ShareAlike condition, but it does **not** waive EDRDG's additional conditions
  (update procedure, no copyright claim, About/Sources acknowledgement) or Tatoeba's
  per-sentence attribution. Those still apply to the JMdict and Tatoeba material.
- You **may not** relicense Jitendex's or JMdict's material as GPL-3.0 in the sense of
  replacing their licence. Their material remains available under CC BY-SA 4.0 (and, for
  JMdict, EDRDG's additional conditions). A recipient of the GPL-3.0 adaptation must comply
  with both the GPL-3.0 for AgentDex's contributions and CC BY-SA 4.0 for the upstream
  material.
- You **may not** use GPL-2.0, MIT, proprietary terms, CC0 or CC BY for the adaptation.
  Those are not BY-SA Compatible Licenses for CC BY-SA 4.0 material and would violate
  share-alike.

### 4.2 Why CC BY-SA 4.0 is the better choice

1. **It is the upstream licence.** Jitendex and JMdict are CC BY-SA 4.0. Using the same
   licence keeps the notices simple and makes downstream compliance a single set of
   obligations for the data.
2. **It is a content licence.** CC BY-SA 4.0 was written for works and databases. GPLv3 was
   written for software: it uses terms such as "source code", "object code",
   "Corresponding Source" and "Installation Information" that do not map cleanly onto a
   JSON dictionary. A GPLv3-licensed dictionary raises unnecessary questions about what
   the "source" is.
3. **It avoids a false signal to app developers.** Many developers see "GPL" and assume
   their app must be GPL. The dictionary is data; apps such as Droid Sentence Miner can
   read it without becoming GPL. CC BY-SA 4.0 says what the obligation actually is:
   attribution and share-alike for the data.
4. **It preserves the commons.** CC BY-SA 4.0's share-alike is designed for creative
   works and databases. It keeps improvements to the dictionary open without imposing
   software-style source-distribution rules on unrelated programs.

### 4.3 Licence matrix for the data

| Licence for the adaptation | Allowed? | Reading |
| --- | --- | --- |
| CC BY-SA 4.0 | Yes | Same licence as upstream; recommended. |
| CC BY-SA 4.0 or later | Yes | Same licence elements; 4.0 is the natural choice. (3.0 is earlier, not "this version or later"; 4.0 material may not be adapted under 3.0.) |
| GPL-3.0 | Yes, one-way | A BY-SA Compatible License. Upstream remains CC BY-SA; GPLv3 terms apply to AgentDex's contributions. Not recommended. |
| GPL-2.0 | No | Not a BY-SA Compatible License; no share-alike compatibility. |
| MIT / Apache-2.0 / proprietary | No | No share-alike; would violate CC BY-SA 4.0 section 3(b). |
| CC BY 4.0 | No | No share-alike. |
| CC0 | No | Would waive the share-alike that the upstream licence requires. |
| Public domain | No | Same problem as CC0; upstream material is not yours to dedicate. |

### 4.4 If a downstream distributor wants GPLv3

A distributor that combines AgentDex data with GPLv3 code may:

1. Keep the data under CC BY-SA 4.0 and distribute it alongside the GPLv3 code as a
   separate work (the usual case; mere aggregation does not change either licence).
2. Or exercise the one-way compatibility: distribute the adaptation under GPLv3, include
   the GPLv3 text, keep the CC BY-SA 4.0 notices and attributions for Jitendex, JMdict and
   Tatoeba, and state what changed. The upstream material is still available under
   CC BY-SA 4.0.

AgentDex itself should not do option 2 by default. It adds complexity and does not improve
compliance.

---

## 5. Attribution strings

### 5.1 `index.json`

Use a title that does not present AgentDex as Jitendex. Suggested metadata:

```json
{
  "title": "AgentDex [2026-12-14]",
  "revision": "0.1.0",
  "author": "Wilson Neto and AgentDex contributors",
  "url": "https://github.com/WilsonNet/agentdex",
  "format": 3,
  "sequenced": true,
  "sourceLanguage": "ja",
  "targetLanguage": "ja",
  "description": "AI-generated monolingual Japanese dictionary adapted from Jitendex. Definitions are unreviewed; use as a study aid, not as an authority. AgentDex is not affiliated with Jitendex, EDRDG, Tatoeba or Yomitan.",
  "attribution": "AgentDex compilation and contributions © 2026 Wilson Neto and AgentDex contributors, CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/).\n\nAdapted from Jitendex dictionary files © Stephen Kraus 2023–2026, CC BY-SA 4.0 (https://jitendex.org, https://github.com/Jitendex/Jitendex). Changes: English definitions replaced with AI-generated Japanese definitions; term keys, readings, part-of-speech tags, deinflection rules, sense structure, forms tables, example sentences, and source links retained. AgentDex is not affiliated with or endorsed by Jitendex.\n\nJMdict (EDICT, etc.) dictionary data is provided by the Electronic Dictionary Research and Development Group (EDRDG), CC BY-SA 4.0 (https://www.edrdg.org/edrdg/licence.html). Used via Jitendex. AgentDex does not claim copyright over JMdict material.\n\nExample sentences are provided by Tatoeba contributors, CC BY 2.0 FR (https://tatoeba.org/). Sentence IDs and links are retained; the linked Tatoeba page identifies the sentence author. Japanese paraphrases of the English translations are adaptations of those sentences.\n\nFurigana positioning is derived from JmdictFurigana (https://github.com/Doublevil/JmdictFurigana), CC BY-SA (same as JMdict).\n\nYomitan dictionary format 3. AgentDex contains no Yomitan source code and is not affiliated with Yomitan (GPL-3.0-or-later, https://github.com/yomidevs/yomitan)."
}
```

`revision` is required by Yomitan's index schema; use the AgentDex release version or date,
not Jitendex's revision. Keep the Jitendex source revision in `NOTICE.md` or a separate
`SOURCE.txt` inside the zip.

The readable version of the same attribution:

> AgentDex compilation and contributions © 2026 Wilson Neto and AgentDex contributors,
> CC BY-SA 4.0 (<https://creativecommons.org/licenses/by-sa/4.0/>).
>
> Adapted from Jitendex dictionary files © Stephen Kraus 2023–2026, CC BY-SA 4.0
> (<https://jitendex.org>, <https://github.com/Jitendex/Jitendex>). Changes: English
> definitions replaced with AI-generated Japanese definitions; term keys, readings,
> part-of-speech tags, deinflection rules, sense structure, forms tables, example
> sentences, and source links retained. AgentDex is not affiliated with or endorsed by
> Jitendex.
>
> JMdict (EDICT, etc.) dictionary data is provided by the Electronic Dictionary Research
> and Development Group (EDRDG), CC BY-SA 4.0
> (<https://www.edrdg.org/edrdg/licence.html>). Used via Jitendex. AgentDex does not claim
> copyright over JMdict material.
>
> Example sentences are provided by Tatoeba contributors, CC BY 2.0 FR
> (<https://tatoeba.org/>). Sentence IDs and links are retained; the linked Tatoeba page
> identifies the sentence author. Japanese paraphrases of the English translations are
> adaptations of those sentences.
>
> Furigana positioning is derived from JmdictFurigana
> (<https://github.com/Doublevil/JmdictFurigana>), CC BY-SA (same as JMdict).
>
> Yomitan dictionary format 3. AgentDex contains no Yomitan source code and is not
> affiliated with Yomitan (GPL-3.0-or-later, <https://github.com/yomidevs/yomitan>).

### 5.2 Entry footer

Preserve Jitendex's `attribution` div and add AgentDex's modification marker. Example for
an entry that uses JMdict and a Tatoeba sentence:

```html
<div data-content="attribution">
  <a href="https://www.edrdg.org/jmwsgi/entr.py?svc=jmdict&amp;q=1000110"
     title="JMdict data © James William Breen and EDRDG, CC BY-SA 4.0">JMdict</a> |
  <a href="https://tatoeba.org/en/sentences/show/162365"
     title="Tatoeba sentence 162365 by &lt;author or 'author deleted'&gt;, CC BY 2.0 FR">Tatoeba #162365</a> |
  <a href="https://jitendex.org"
     title="Jitendex © Stephen Kraus, CC BY-SA 4.0; AgentDex replaced the English definitions">Jitendex</a> |
  <a href="https://creativecommons.org/licenses/by-sa/4.0/"
     title="AgentDex data licence">CC BY-SA 4.0</a> |
  <span data-content="agentdex-modification">AgentDex modifications: CC BY-SA 4.0</span>
</div>
```

For an entry without a Tatoeba sentence, omit the Tatoeba link. For a CC0 sentence, use
`Tatoeba #<id> (CC0)` and keep the link. For a deleted author, use "author deleted" rather
than inventing a name. If the entry contains a Jitendex image and the image is included in
the zip, keep Jitendex's `graphic-attribution` block unchanged.

The footer is a pointer, not the full licence. The zip must also contain `NOTICE.md` and
the CC BY-SA 4.0 text (or a link to it).

### 5.3 EDRDG acknowledgement

EDRDG's sample for a publication fits the dictionary itself:

> This publication has included material from the JMdict (EDICT, etc.) dictionary files in
> accordance with the licence provisions of the Electronic Dictionaries Research Group.
> See <https://www.edrdg.org/>

EDRDG's sample for a software package fits a downstream app:

> This package uses the JMdict/EDICT and KANJIDIC dictionary files. These files are the
> property of the Electronic Dictionary Research and Development Group, and are used in
> conformance with the Group's licence.

Use one of these in the "Sources"/"About" screen of any app that displays AgentDex, plus
the per-entry footer links.

### 5.4 Tatoeba per-sentence attribution

Display format:

```text
「私は、このＣＤプレイヤーをただで得ました。」
Tatoeba #162365, by <username> (or "author deleted"), CC BY 2.0 FR
https://tatoeba.org/en/sentences/show/162365
Japanese paraphrase by AgentDex, CC BY-SA 4.0
```

The author name is required "if supplied". Tatoeba supplies it in
`jpn_sentences_detailed.tsv` and in the API's `user.username`; use it when present. If the
author is deleted, the honest fallback is "Tatoeba contributor (author deleted)" plus the
sentence link.

### 5.5 Files inside the zip

Yomitan ignores extra files in the zip. Include:

- `index.json` with the attribution above,
- `NOTICE.md` (or `NOTICE.txt`) with the full component notices,
- `LICENSE-DATA` with the CC BY-SA 4.0 text,
- `LICENSE-CODE` optionally, if the zip also contains build code (it normally should not),
- `SOURCE.txt` with the pinned Jitendex release, its URL and SHA-256,
- `credits-tatoeba.json` optionally, mapping sentence IDs to authors and licences.

Do not strip these files when re-zipping.

---

## 6. Compliance checklist

### 6.1 Maintainers / release

- [ ] Keep the data licence **CC BY-SA 4.0** and the code licence **MIT**; do not relicense
      the data to MIT, proprietary or GPL-2.0.
- [ ] Keep the Jitendex attribution, copyright notice, licence notice and source URL in
      `NOTICE.md` and `index.json`.
- [ ] Keep EDRDG's attribution, licence link and no-copyright-claim statement. Credit
      "James William Breen and the Electronic Dictionary Research and Development Group".
- [ ] Keep Tatoeba's per-sentence ID, link, author (where available) and licence. Add the
      author enrichment to the build; do not rely on a bare "Tatoeba" link.
- [ ] Credit JmdictFurigana if furigana positioning is copied.
- [ ] Do not copy `jitendex/graphics`, `jitendex/HanaMinA` or pronunciation audio unless
      their per-file licences and attributions are preserved. If you keep `graphic` HTML,
      copy the files and the `graphic-attribution` block, or strip the blocks cleanly.
- [ ] Do not copy Jitendex C# code (AGPL-3.0-or-later) or Yomitan JS/schemas
      (GPL-3.0-or-later) into the MIT codebase.
- [ ] Do not copy Jitendex's `indexUrl`/`downloadUrl`; leave `isUpdatable` absent, or set
      it true only with AgentDex's own valid URLs.
- [ ] Include `NOTICE.md`, `LICENSE-DATA`, a `SOURCE.txt` and the attribution in the zip.
- [ ] Record the pinned Jitendex release and its SHA-256; document the refresh command.
      EDRDG requires an update procedure.
- [ ] State that AgentDex is not affiliated with or endorsed by Jitendex, EDRDG, Tatoeba or
      Yomitan.
- [ ] Use "Jitendex" only descriptively. Do not put it in the dictionary title or imply
      endorsement.

### 6.2 Redistributors (apps, sites, forks)

- [ ] Keep `NOTICE.md`, `LICENSE-DATA` and the `index.json` attribution intact.
- [ ] If you modify the data, state what changed and keep CC BY-SA 4.0 (or a BY-SA
      Compatible License).
- [ ] Show a "Sources"/"About" screen with Jitendex, JMdict/EDRDG, Tatoeba and
      JmdictFurigana credits. A startup splash alone does not satisfy EDRDG.
- [ ] If you display entries, keep the per-entry JMdict and Tatoeba links. EDRDG asks for
      acknowledgement on each screen display unless the material is mixed with other
      sources, in which case a general acknowledgement is sufficient; keeping the links is
      the safer choice.
- [ ] For every Tatoeba sentence you display, show the sentence ID, author (or "author
      deleted") and licence; say that the Japanese paraphrase is an adaptation.
- [ ] Do not add DRM or other terms that restrict the rights CC BY-SA 4.0 grants.
- [ ] Do not claim copyright over Jitendex, JMdict/EDRDG or Tatoeba material.
- [ ] If you bundle the data with GPL code, keep the data notices; mere aggregation does
      not relicense the data.
- [ ] If you use the one-way GPLv3 compatibility, include the GPLv3 text, keep the CC BY-SA
      notices and say what changed.
- [ ] Keep the data reasonably updated; EDRDG treats a missing update procedure as a
      licence violation.
- [ ] If you copy images or audio, follow each file's licence; do not add NC or ND assets
      to a CC BY-SA 4.0 dataset.

### 6.3 Contributors

- [ ] By contributing, you agree that dictionary content is CC BY-SA 4.0 and code is MIT.
- [ ] Do not copy text from Weblio, goo辞書, コトバンク, 大辞泉, 大辞林, 新明解, 三省堂,
      Wiktionary or any other dictionary, even with minor edits.
- [ ] AI-assisted definitions must be reviewed for accidental reproduction of in-copyright
      dictionary phrasing.
- [ ] Do not copy Jitendex C# code or Yomitan JS/schemas into this repository.
- [ ] Preserve source IDs and links. Do not strip attribution when editing a batch.
- [ ] For a Tatoeba example, record the sentence ID, author (if available) and licence.
- [ ] For an image, record the source URL, author and licence; no NC/ND assets in the
      CC BY-SA 4.0 dataset.
- [ ] Do not use the Jitendex name as the product name or imply endorsement.

---

## 7. Risks and open items

### 7.1 AI output reproducing in-copyright dictionary phrasing

The largest non-licence risk is that an LLM reproduces phrasing from a dictionary it was
trained on (三省堂, 新明解, 岩波, 大辞泉, 大辞林, Weblio, goo辞書, Wiktionary, etc.). The
STYLE_GUIDE prohibits this, but a prompt is not a guarantee.

Mitigations:

- Prompt for original wording and explicitly forbid quoting or close-paraphrasing those
  dictionaries.
- Run an n-gram/shingle overlap check against a reference corpus of in-copyright
  dictionaries for internal review only; do not redistribute the reference corpus.
- Have a native speaker review samples of each batch.
- Keep provenance: model, prompt version, source gloss, generation date. That makes a
  takedown or repair possible.
- Publish a takedown/contact route and remove or rewrite suspect entries promptly.
- Do not claim in `NOTICE.md` that the text is "original" in a way that denies the
  Jitendex derivation. Say "AI-generated adaptations of Jitendex's English glosses,
  checked for copying from other dictionaries".

### 7.2 Tatoeba attribution and deletions

- Jitendex's footer links to Tatoeba but does not quote the author. Tatoeba's terms say
  the reuser must quote the author. This is the clearest current gap. Add author names
  from `jpn_sentences_detailed.tsv` / the API.
- Some authors are deleted (`\N` / `user: null`). Use "Tatoeba contributor (author
  deleted)" and keep the link.
- A few Japanese sentences are CC0. Mark them; do not attribute them as CC BY 2.0 FR if
  you know they are CC0 (attribution is still polite, but the licence differs).
- A sentence may carry a different licence (the API exposes `license`). Check before
  including it in a commercial CC BY-SA dataset.
- Keep sentence IDs so a deleted or disputed sentence can be removed.

### 7.3 Share-alike on derived data

- A translation, format conversion, subset, or app database built from a substantial part
  of AgentDex is Adapted Material and must stay CC BY-SA 4.0 (or a compatible licence).
- An Anki deck that embeds AgentDex definitions is not automatically a "collection" that
  escapes share-alike; the copied definitions remain CC BY-SA. The deck's original content
  can be under another licence, but the AgentDex-derived parts are not.
- A website that displays AgentDex entries must credit the sources and keep the licence
  notice. The site's code can be proprietary or MIT; the data cannot.
- The one-way GPLv3 compatibility is available, but it does not let a redistributor drop
  the CC BY-SA notices.

### 7.4 Jitendex graphics, audio and furigana

- Jitendex's term entries include `graphic` blocks with Wikimedia Commons images and
  per-image attribution (for example CC BY-SA 3.0). Copying the term HTML without the
  images produces broken images; copying the images without the attribution violates the
  image licences.
- Pronunciation audio is Kanji alive, CC BY 4.0. AgentDex does not ship it.
- HanaMinA SVGs have their own licence file. AgentDex does not ship them.
- Furigana positioning is JmdictFurigana, CC BY-SA. Credit it if used.
- Decision needed in the build: keep images + attribution, or strip `graphic` blocks.

### 7.5 Names and trademarks

- **Jitendex**: a project name of Stephen Kraus. Descriptive use ("a port of Jitendex",
  "adapted from Jitendex") is nominative and is what the licence and attribution require.
  Do not use it as the AgentDex product name, logo, or in a way that suggests endorsement.
  Do not title the dictionary "Jitendex 日本語版"; use "AgentDex" and explain the
  relationship in the description.
- **AgentDex**: no trademark clearance has been done. An unrelated npm package named
  `agentdex` and the site `agentdex.store` exist; GitHub has several unrelated `agentdex`
  repositories. This is a confusion/branding risk, not a licensing blocker. If the project
  grows, consider a distinctive name or a qualifier such as "AgentDex Japanese Dictionary".
- **Yomitan**: use "Yomitan format" descriptively. Do not imply that Yomitan endorses
  AgentDex. The dictionary is not an official Yomitan dictionary.
- **EDRDG / JMdict / Tatoeba**: use the names only to credit the sources; do not imply
  endorsement.

### 7.6 EDRDG update requirement

EDRDG's licence is unusual: for software packages, servers and apps that use the files, it
requires a procedure for regular updating. AgentDex pins a Jitendex release
(`data/source.lock.json`) and can refresh it with
`python -m agentdex.fetch_source --latest`. Document that path in the README and in the
zip's `SOURCE.txt`, and refresh on a stated cadence. A frozen 2026 snapshot with no update
path is the kind of thing EDRDG's licence language targets.

One concrete issue: `agentdex/source.py:fetch_latest` queries
`Jitendex/Jitendex/releases/latest`, but the `jitendex-yomitan.zip` assets are published
under `stephenmk/stephenmk.github.io`. The pinned lock file uses the correct URL;
`--latest` should be pointed at the same release feed before it can serve as the EDRDG
update procedure.

On each refresh, re-read the new `index.json` attribution and the Jitendex Legal page. The
upstream notice can change, and the pinned release in `NOTICE.md`/`SOURCE.txt` must be
updated with it.

### 7.7 AI copyright uncertainty

Purely AI-generated text may not be protected by copyright in some jurisdictions. That
does not weaken the upstream CC BY-SA obligations, but it affects how AgentDex describes
its own rights. Use "to the extent of the project's rights" language; do not claim
exclusive copyright over the AI output. The compilation and human edits are separately
protectable.

### 7.8 Code provenance and mixed code/data files

- The Python build code is original; MIT is fine for the code.
- Jitendex's current C# code is AGPL-3.0-or-later. Do not copy it into this repository.
- Yomitan's JavaScript and JSON schemas are GPL-3.0-or-later. Do not vendor them.
- Some code files embed data derived from Jitendex/JMdict: `agentdex/tags_ja.py` (tag
  names, categories and descriptions), `agentdex/transform.py` (localized reference,
  extra-info and language labels), and `agentdex/build.py` (attribution strings, which are
  notices rather than creative data). The MIT code licence covers the Python; the derived
  tables are CC BY-SA 4.0. Add a header to those files saying so, or move the tables into
  `data/` and keep them under `LICENSE-DATA`. The current `LICENSE-CODE` alone is not a
  complete statement for those tables.
- If a future contributor ports code from either project, mark the file, keep the original
  licence, and update `LICENSE-CODE`/`NOTICE.md`. A mixed repository needs clear per-file
  notices.

---

## 8. Current NOTICE.md and README review

### 8.1 What was already accurate

- AgentDex is a derivative of Jitendex; Jitendex is CC BY-SA 4.0.
- JMdict is used through Jitendex; Tatoeba examples are CC BY 2.0 FR.
- Yomitan is GPL-3.0-or-later and AgentDex does not include Yomitan source code.
- The share-alike list (credit, link, indicate changes, distribute under CC BY-SA 4.0) is
  correct as far as it goes.

### 8.2 What was missing or imprecise

- Jitendex's **code** is AGPL-3.0-or-later; the README said "Jitendex is ... licensed
  CC BY-SA 4.0" without limiting that to the dictionary files.
- The **JmdictFurigana** source was not credited.
- EDRDG's **extra conditions** (update procedure, no copyright claim, copies/links to the
  licence, per-screen/About-screen acknowledgement) were not stated.
- Tatoeba's **per-sentence author** requirement was reduced to "carry a Tatoeba link".
  A link is useful but does not literally quote the author.
- The **AI-generated content** section called the text "original text, not copied from a
  published dictionary". The text is an adaptation of Jitendex's English glosses; that
  sentence overstated originality.
- The Yomitan section stated as fact that the format "is not a derivative of Yomitan
  code". That is the right conclusion, but it is a legal reading, not a licence statement.
- Jitendex's **graphics/audio/HanaMinA** material was not mentioned. AgentDex does not
  ship it, but a future build could copy it accidentally.
- The **update procedure** required by EDRDG was not documented.
- No `NOTICE`/`LICENSE-DATA`/`SOURCE.txt` requirement for the zip was stated.

### 8.3 Patches applied

See the current files for the exact text. The patches:

- `NOTICE.md`: added JmdictFurigana; clarified Jitendex data vs code; stated EDRDG's
  additional conditions and the correct copyright holder; required Tatoeba per-sentence
  author attribution; rewrote the AI section as adaptation; clarified Yomitan; added a
  "not redistributed" note for graphics/audio/HanaMinA; added the no-copyright-claim,
  update-procedure and no-affiliation statements.
- `README.md`: limited the Jitendex CC BY-SA statement to the dictionary files; noted
  Jitendex's AGPL code is not used and that embedded data tables stay CC BY-SA; replaced
  the absolute "must stay CC BY-SA 4.0" with "CC BY-SA 4.0 or a BY-SA Compatible License,
  and we use CC BY-SA 4.0"; corrected the "Why not GPL-3.0?" explanation to mention the
  one-way compatibility; added JmdictFurigana to Credits; marked the port as unofficial.

No other files were changed by the licensing pass.

### 8.4 Current build output: status

Updated after the build was aligned with this review:

1. **`ATTRIBUTION`** now includes AgentDex's CC BY-SA notice, the licence URL, Jitendex's
   years, an explicit changes statement, JmdictFurigana, EDRDG conditions, and the
   no-affiliation note. **Resolved.**
2. **License files in the zip.** `build.py` writes `NOTICE.md`, `LICENSE-DATA`,
   `licenses/OFL-1.1.txt`, and `SOURCE.txt` (pinned release URL and SHA-256) alongside the
   banks. **Resolved.**
3. **Graphics.** `build.py` copies `jitendex/graphics/` and `jitendex/HanaMinA/` from the
   pinned source, so image paths resolve and each entry keeps its `graphic-attribution`
   block. **Resolved.**
4. **Tatoeba author/licence.** The example box keeps `source` and `source-type="tat"`;
   per-sentence author names are not embedded. The NOTICE links each sentence ID to its
   Tatoeba page, where the author and licence are shown. A future `credits-tatoeba.json`
   enrichment (from `jpn_sentences_detailed.tsv`) is recommended. **Open, documented.**
5. **`isUpdatable`.** Absent. **Resolved.**
6. **`styles.css`.** Header comment retained. **Resolved.**

---

## 9. Sources

All checked 2026-12-14.

**Jitendex**

- Legal page: <https://jitendex.org/pages/legal.html>
- Repository: <https://github.com/Jitendex/Jitendex>
- Published Yomitan zip 2026.11.23.0:
  <https://github.com/stephenmk/stephenmk.github.io/releases/tag/2026.11.23.0>
- Code licence (AGPL-3.0-or-later):
  <https://github.com/Jitendex/Jitendex/blob/dotnet/COPYING>

**JMdict / EDRDG**

- Licence statement: <https://www.edrdg.org/edrdg/licence.html>
- Sample acknowledgements: <https://www.edrdg.org/edrdg/sample.html>
- JMdict project: <https://www.edrdg.org/wiki/index.php/JMdict-EDICT_Dictionary_Project>

**Tatoeba**

- Terms of use: <https://tatoeba.org/en/terms_of_use>
- Downloads: <https://tatoeba.org/en/downloads>
- Japanese detailed export:
  <https://downloads.tatoeba.org/exports/per_language/jpn/jpn_sentences_detailed.tsv.bz2>
- Japanese CC0 export:
  <https://downloads.tatoeba.org/exports/per_language/jpn/jpn_sentences_CC0.tsv.bz2>
- CC BY 2.0 FR deed: <https://creativecommons.org/licenses/by/2.0/fr/deed.en>
- CC BY 2.0 FR legal code: <https://creativecommons.org/licenses/by/2.0/fr/legalcode.fr>

**Creative Commons**

- CC BY-SA 4.0 deed: <https://creativecommons.org/licenses/by-sa/4.0/>
- CC BY-SA 4.0 legal code: <https://creativecommons.org/licenses/by-sa/4.0/legalcode.en>
- Compatible licences: <https://creativecommons.org/compatible-licenses/>
- FAQ (CC and software, GPL compatibility, databases):
  <https://creativecommons.org/faq/>

**Yomitan**

- Repository: <https://github.com/yomidevs/yomitan>
- Licence: <https://github.com/yomidevs/yomitan/blob/master/LICENSE>
- Making dictionaries:
  <https://github.com/yomidevs/yomitan/blob/master/docs/making-yomitan-dictionaries.md>
- Schemas: <https://github.com/yomidevs/yomitan/tree/master/ext/data/schemas>
- Recommended dictionaries:
  <https://github.com/yomidevs/yomitan/blob/master/ext/data/recommended-dictionaries.json>

**GNU**

- GPL FAQ, "In what cases is the output of a GPL program covered by the GPL too?":
  <https://www.gnu.org/licenses/gpl-faq.html#WhatCaseIsOutputGPL>

**Berne Convention**

- WIPO Lex text: <https://www.wipo.int/wipolex/en/text/283698>
- WIPO Berne Convention page: <https://www.wipo.int/treaties/en/ip/berne/>

**JmdictFurigana**

- Repository: <https://github.com/Doublevil/JmdictFurigana>

---

## 10. Review log

| Date | Change |
| --- | --- |
| 2026-12-14 | Initial review: verified Jitendex 2026.11.23.0, EDRDG, Tatoeba, Yomitan, CC compatibility; corrected NOTICE and README; added this document. |
