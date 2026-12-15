---
version: 1
slug: "site-src-pages-index-astro"
primary_target: "site/src/pages/index.astro"
related_targets: []
---

# Supaidex online dictionary — home, search, browse, entry

Scope: the public GitHub Pages dictionary app at `/supaidex/`. Primary route is the single
working surface: home (today's word + 拾い読み picks), search results (word + definition
modes), kana-row browse, and entry view (with same-reading homophones and reading/kanji
explore chips), with shareable `?q=`, `?mode=`, `?row=`, `?entry=` URLs.

Mode: Operate. The visitor is here to look up a Japanese word or reading quickly, and to
keep browsing words for fun. Familiar web controls (search input, mode toggle, links,
buttons) stay platform-standard.

Audience/job: Japanese learners and Yomitan / Droid Sentence Miner users looking up a word
or reading, scanning senses, examples, notes, forms, and cross-references, then moving on
(or wandering to a homophone / random word).

Success: the search field is immediately usable; typing shows matching entries quickly;
every one of the 211,900 real sequences is reachable and linkable; definitions, examples,
xrefs, attribution, and the pre-alpha AI warning survive; mobile works at 360 px; a
visitor can keep finding interesting words without typing (拾い読み, 今日の言葉, おまかせ,
kana tabs, same-reading list, kanji/reading chips).

Content: Supaidex full port (Jitendex 2026.11.23.0): 211,900 real sequences, 437,367 rows,
357,120 senses, 176 term banks; Japanese definitions; Tatoeba examples; JMdict/Jitendex
attribution.

## Direction contract

THESIS: A working dictionary lookup that takes its visual world from a Japanese 国語辞典's
dense page and fore-edge thumb index, not Jisho's neutral link list or a default SaaS
search shell.

OWN-WORLD: Cool thin-paper ground (#edf1eb) and lighter sheet (#fbfcf8), deep indigo ink
(#14272f) and shell (#173642), hairline indigo rules, full-flat kana-row thumb tabs in five
和色 (藍 #2d5b7a, 若竹 #46745a, 山吹 #d8a127, 朱 #b33d28, 藤 #6f5b91) painted only on the
live fore-edge index, Shippori Mincho B1 700 for headwords, platform Japanese gothic stack for UI and
definitions. No rounded cards, no shadows, no gradients.

STORY: The visitor types a word, reading, or romaji and immediately sees compact dictionary
rows ranked by match and commonness; the fore-edge tab for the word's kana row lights up.
They open an entry, read numbered senses and examples, follow xrefs, see same-reading
homophones ("同じ読みのことば") and kanji/reading chips, or jump through the kana tabs,
today's word, 拾い読み picks on home, and random word. Focus on the search field offers
example chips; definition mode shows snippets. Trust comes from density, precision,
visible attribution, and the honest AI warning.

FIRST VIEWPORT: Deep indigo masthead (Supaidex wordmark + 今日の言葉 / おまかせ / GitHub + flat sheet Yomitan download CTA at the far right, icon+辞書 on mobile),
then a full-width paper search band with a large standard input and flat 語句/定義 toggle;
below it the dictionary sheet shows today's word in large Mincho with its reading, tags,
and first senses, while the right fore-edge rail carries the ten colored kana tabs and the
active row protrudes. On mobile the tabs become a horizontal colored band under the search
input. Search is focused/reachable at the top; no marketing hero. Focusing the search field
reveals a compact example-chip row.

FORM: Chosen from seven grounded directions as candidate 4 (live fore-edge thumb index with
a cool-paper dictionary page), seed:96535566696a4f5b.

Challenger verdicts: Ikeda datamatics — declined (keeps data-density discipline: hairline
tabular result rows and ink/paper contrast). Metro typographic tiles — declined (keeps
full-flat color fields: kana tabs own saturated blocks, active tab floods its block).
Crouwel grid specimen — declined (keeps alignment-grid discipline: visible column rules,
tabular numerals, cell-snapped tabs). Airport yellow wayfinding — declined (keeps one
saturated band owning wayfinding state, never ambient decoration). Streaming wall —
declined (keeps focus-by-expansion discipline: active result row expands vertically with
metadata, others recede). Boarding pass / gate board — declined (keeps stable row identity
and compact pinned metadata while results re-filter in place).

FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance.
