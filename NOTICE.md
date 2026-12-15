# NOTICE

Supaidex is a derivative work of **Jitendex**, which is itself derived from **JMdict** and
includes example sentences from **Tatoeba**. Supaidex is not affiliated with or endorsed by
Jitendex, EDRDG, Tatoeba or Yomitan.

## Jitendex

- Title: Jitendex
- Author: Stephen Kraus
- URL: https://jitendex.org
- Source: https://github.com/Jitendex/Jitendex
- License: Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0)
  for the dictionary files. Jitendex's build code is AGPL-3.0-or-later; Supaidex does not
  copy or include it.
- Copyright: © Stephen Kraus 2023–2026
- Pinned data release: 2026.11.23.0 (`data/source.lock.json`)

Supaidex copies Jitendex's term keys, readings, part-of-speech tags, deinflection rules,
sense structure, form tables, and example sentences, and replaces the English definitions
with AI-generated Japanese definitions. The result is an adaptation and must be
distributed under CC BY-SA 4.0 or a BY-SA Compatible License. Supaidex uses CC BY-SA 4.0.

## JMdict / EDRDG

- Title: JMdict
- Publisher: Electronic Dictionary Research and Development Group (EDRDG)
- URL: https://www.edrdg.org/jmdict/j_jmdict.html
- License: Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0),
  plus EDRDG's additional conditions:
  https://www.edrdg.org/edrdg/licence.html
- Copyright: © James William Breen and the Electronic Dictionary Research and
  Development Group (EDRDG)

JMdict data is used through Jitendex. Entries that derive from JMdict carry a JMdict link
in their attribution footer. Supaidex does not claim copyright over JMdict material.

For software packages, servers and apps that use the files, EDRDG additionally requires:
acknowledgement in the documentation and on an About/Sources screen (not only a launch
page); copies of, or links to, the licence and documentation; acknowledgement on each
screen that displays JMdict-derived entries, unless the entries are mixed with other
sources, in which case a general acknowledgement is enough; and a procedure for regularly
updating the data. Supaidex refreshes its pinned Jitendex release from the current Jitendex
data release; the refresh procedure is in `docs/licensing.md`.

## Tatoeba

- Title: Tatoeba example sentences
- URL: https://tatoeba.org/
- License: CC BY 2.0 FR (https://creativecommons.org/licenses/by/2.0/fr/)
- Copyright: © the individual Tatoeba contributors; see each sentence page

Japanese example sentences and their source IDs are kept from Jitendex. Each Tatoeba
example must keep its sentence ID and link. Tatoeba's terms require quoting the sentence
author: the distributed data must record the author where Tatoeba supplies a username; if
the author was deleted, the footer says "author deleted" and keeps the sentence link. The
Japanese paraphrase of the English translation is an adaptation of the Tatoeba sentence.
CC0 sentences should be marked as CC0. See `docs/licensing.md` for the enrichment step.

## JmdictFurigana

- Title: JmdictFurigana
- URL: https://github.com/Doublevil/JmdictFurigana
- License: Creative Commons Attribution-ShareAlike (same as JMdict)

Furigana positioning in examples (and any headword ruby) is derived from JmdictFurigana.

## Yomitan

- Title: Yomitan
- URL: https://github.com/yomidevs/yomitan
- License: GPL-3.0-or-later (the Yomitan application)

Supaidex produces files in Yomitan's documented dictionary format. The format is a data
interchange format; Supaidex does not copy Yomitan's source, schemas or stylesheets, and
it is not affiliated with or endorsed by Yomitan.

## Bundled media

Jitendex's dictionary zip contains per-entry graphics (each with its own per-file
attribution; Jitendex stores a `graphic-attribution` block, often a Wikimedia Commons or
Flickr link) and HanaMinA glyph SVGs (Hanazono Mincho, SIL Open Font License 1.1).
Supaidex ships those files so the preserved glossary image nodes resolve in Yomitan:

- **Graphics** (`jitendex/graphics/`): the entry keeps its `graphic-attribution` block with
  the author, source link, and license. Do not strip it.
- **HanaMinA** (`jitendex/HanaMinA/`): Hanazono font project, SIL OFL 1.1. The license text
  is in `licenses/OFL-1.1.txt`.
- **Audio**: Jitendex's MDict build contains pronunciation audio from Kanji alive
  (CC BY 4.0). Supaidex does not ship that audio.

## Frequency ranking

`data/frequency.json` is a derived ranking used to choose the seed vocabulary. It is built
from Japanese Wikipedia (Wikipedia contributors, CC BY-SA 4.0) and Tatoeba Japanese
sentences (Tatoeba contributors, CC BY 2.0 FR), with readings normalized against JMdict
(EDRDG, CC BY-SA 4.0). It is not shipped inside the dictionary zip. See
`docs/frequency-source.md` for the method and attribution text.

## AI-generated content

The Japanese definitions, notes, paraphrases, and cross-reference glosses were generated
with large language models and edited programmatically. They are adaptations of Jitendex's
English glosses, not independent works: a translation or close paraphrase of a protected
text is a derivative work. They are not copied from a third-party published dictionary,
but they are derived from Jitendex. AI models can reproduce phrasing from their training
data; report suspected overlap so it can be removed. The generated text is made available
under CC BY-SA 4.0 as part of the adaptation, to the extent of the project's rights. AI
output can be wrong; see the warning in the README.

## Share-alike

If you redistribute Supaidex, a modified version, or a dictionary built from a substantial
part of its data, you must:

1. credit Jitendex, JMdict/EDRDG, Tatoeba, and JmdictFurigana,
2. link to the CC BY-SA 4.0 license,
3. indicate that changes were made,
4. distribute the adapted data under CC BY-SA 4.0 or a BY-SA Compatible License.

The upstream material remains under its own notices; Supaidex does not claim copyright
over it. Keep the data updated as EDRDG requires. See
https://creativecommons.org/licenses/by-sa/4.0/ for the full terms and
`docs/licensing.md` for the compliance checklist.
