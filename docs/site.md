# Supaidex web dictionary (GitHub Pages)

Live site (after the GitHub rename + Pages deployment): **https://wilsonnet.github.io/supaidex/**

The site is a static Astro 7 + Tailwind CSS 4 app in `site/`, deployed by
`.github/workflows/pages.yml` to GitHub Pages. All search runs in the browser over
prebuilt static data generated from the pinned Jitendex source and
`data/full/definitions.jsonl.gz`. There is no backend, no database server, no cookie,
and no analytics.

## What the site does

- **Word search** by kanji, kana, katakana, or romaji (`食べる`, `たべる`, `taberu`).
  Matches headwords and readings; redirects/old spellings open their target entry.
- **Deinflection**: conjugated forms are returned to dictionary form (`食べた → 食べる`,
  `読んで → 読む`, `高かった → 高い`, `静かだった → 静か`, `来た → 来る` while still keeping
  the exact interjection 来た, `した → する` while still keeping 下/舌). Rules are an
  independent TypeScript implementation inspired by Yomitan's transform-chain model; no
  Yomitan GPL code is copied.
- **Definition search** (`定義`): character-bigram inverted index over definitions,
  notes, and info lines, with AND semantics across space-separated terms. 2+ characters
  per term. Results are ranked by commonness, and the top 12 rows load their definition
  snippets from entry chunks.
- **Dictionary entry view** with senses, numbered markers, POS/misc tags, examples and
  paraphrases (ruby + keyword highlighting preserved), xrefs/antonyms, forms tables with
  marker legends, graphics/attribution, and entry footer attribution.
- **Browsing for fun**: kana-row **fore-edge thumb index** (あ〜わ) opens a 24-word
  browse list per row; **今日の言葉** (deterministic daily word + full entry);
  **おまかせ** (random from a 2,048-word common pool); **拾い読み** (six daily picks
  across rows on home); each entry's **この言葉から広がる** block loads same-reading
  homophones from the index and offers reading/kanji search shortcuts, plus a random
  button. Xrefs and antonyms remain clickable in the entry body.
- **Shareable, history-aware URLs**: `?q=`, `&mode=def`, `?row=あ`, `&entry=<sequence>`;
  browser back/forward restores state; no full reload for in-app navigation.
- **Yomitan download**: the sticky header on home and every static entry page carries a
  large sheet download CTA (`Yomitan 用 / 辞書をダウンロード`, icon + `辞書` below 640px)
  linking to `/supaidex/supaidex-full.zip` with `download`/`type="application/zip"`.
  The Pages workflow copies the freshly built `dist/supaidex-full.zip` (37.5 MiB,
  39,287,863 bytes) into `site/public/` before the Astro build, so the direct download is
  always in sync with the site data and needs no release tag. The generated file is
  gitignored.
- **Honest framing**: the AI-generated warning is in the footer of every view and on each
  entry; license/attribution links are in the footer; Jitendex/JMdict/Tatoeba attribution
  is rendered per entry.
- **Accessibility**: skip link, focus-visible styles, `/` focuses search, Escape clears,
  IME composition guarded, aria-live status, labeled tabs/controls, reduced-motion
  support, `lang="ja"` on Japanese content, 360 px layout with no horizontal overflow.

## Search strategy research and decision

Constraints: GitHub Pages is static hosting (soft limits: 1 GB site, 100 GB/month
bandwidth, 10 builds/hour, 10-minute deploy timeout). Full data is 211,900 unique real
sequences, 297,779 real rows (437,367 rows incl. redirects), 663,399 word-index entries
(term + reading keys for real + redirect rows), and 246,813 unique senses.

Options evaluated:

| Option | Why not the default choice |
| --- | --- |
| Monolithic raw JSON | Word index alone is 663,399 records (~86 MB raw / ~22 MB gzip); downloading everything on first load is unacceptable on mobile. |
| SQLite WASM (`sql.js` / `sql.js-httpvfs`) | Nice SQL/FTS, but `httpvfs` requests many 1 KiB pages with HTTP Range; GitHub Pages gzip sits in front of responses (range requests need uncompressed files), and the VFS is read-only with fragile page-size/worker setup. A full DB download is also tens of MB. |
| Turso `@tursodatabase/database-wasm` | In-process SQLite-compatible engine, but the Wasm build is ~11.6 MB raw / ~3.9 MB gzipped before any data; FTS is excluded from the Wasm build (`@tursodatabase/database-wasm` docs/manual); it still needs a whole database file and turso-style OPFS/worker plumbing. |
| Pagefind / general static search index | Built for HTML docs, not 212k structured dictionary entries with deinflection + homophone browsing; produces large index and less control over ranking/data shape. |
| **Custom prebuilt sharded JSON (chosen)** | Tiny initial payload, 1–2 small fetches per lookup, deterministic, zero runtime Wasm, easy GitHub Pages hosting and caching, data fully derived from the built dictionary. |

This follows Yomitan's lookup model (exact/prefix expression+reading search,
deinflection before lookup, sequence grouping, commonness/star ranking) while replacing
IndexedDB's dozens of queries per lookup with static prebuilt shards. Unlike Yomitan,
search works without installing anything.

### Data layout

Generated by `tools/site_data.py` into `site/public/dict/` (gitignored; built in CI):

```
dict/
├── meta.json                 revision, counts, 2,048-word random pool, kana-row counts,
│                             entry bucket list (7.8 KB gzip)
├── browse.json               24 top entries per kana row + row counts (8.8 KB gzip)
├── word/
│   ├── manifest.json         sorted shard start/end keys + 204 single-char top chars
│   │                         (25.1 KB gzip)
│   ├── chunks/0..1894.json   663,399 records; avg 11.3 KB gzip, max 15.4 KB
│   └── top/<hex>.json        top 36 records for common single-character queries
├── entries/<bucket>.json     917 buckets keyed by floor(sequence / 2048); full parsed
│                             HTML + row metadata; avg 25 KB gzip, p95 33.5 KB
├── seo.json                  2,266 static-page entries: HTML, rows and same-reading
│                             peers for Astro SSR (4.4 MB raw, build-only, gitignored)
├── defs/
│   ├── docs.json             211,900 seq/term/reading/flags/pos arrays (3.0 MB gzip,
│   │                         loaded lazily only in definition mode)
│   └── postings/0..511.json  130,276 bigrams → 4,146,846 delta-varint doc IDs;
│                             avg 14.8 KB gzip, max 41.7 KB
└── media/jitendex/           250 graphics/glyph files (5.0 MB)
```

Key techniques:

- **Word keys**: `NFKC` + lowercase + katakana→hiragana + strip whitespace/middle dots.
  Each real/redirect row is indexed under normalized term and reading.
- **Prefix shards**: records sorted by key, split into 1,895 chunks without splitting
  equal keys. `manifest.json` stores the first/last key per chunk. A prefix lookup binary
  searches `ends` and fetches only overlapping chunks, then filters `key.startsWith`.
  Single-character prefixes with >400 records (204 chars) use a top-36 pre-ranked file
  instead.
- **Romaji**: client-side greedy Hepburn converter (`taberu → たべる`, `gakkou → がっこう`,
  `kanji → かんじ`, `maccha → まっちゃ`); raw ASCII is also tried so Latin headwords like
  `ＰＤＡ` match.
- **Deinflection**: generated candidates carry required rule tokens; rows are filtered by
  `rules` (with POS fallback for な-adjectives whose rules field is empty). High-confidence
  analytic forms run even when an exact headword exists; low-confidence forms (potential,
  na/da forms, etc.) only run when no exact hit exists. Results keep direct exact hits
  first, then deinflected exact forms, then prefix matches, ranked by score/★/length.
- **Entry chunks**: `floor(seq / 2048)` gives a direct bucket path with no runtime index
  lookup; `meta.entryBuckets` avoids 404s for invalid seqs. Only one chunk is fetched per
  entry; hovering/focusing a result prefetches it.
- **Definition bigrams**: normalized text (NFKC, lowercase, kana folded, alphanumeric
  only) produces character-bigram postings. Each posting list is delta-varint encoded and
  base64-wrapped in a JSON bucket keyed by FNV-1a(gram) % 512. A query fetches only the
  buckets for its bigrams and intersects sorted postings. Postings are ordered by document
  priority (score, ★, term length).
- **No raw HTML trust problem**: entry HTML is generated offline by `site_data.py` from
  the pinned zip with explicit escaping and link rewriting; the client only inserts its
  own generated HTML or escaped data.

### Code splitting and assets

- Astro static output ships one interactive HTML page, one CSS file and one JS module,
  plus **2,266 static entry pages** `/word/<seq>/`, `sitemap.xml` (2,267 URLs),
  `robots.txt`, `og-image.png`, and the 37.5 MiB Yomitan download `supaidex-full.zip`.
  Entry pages have no JS bundle; they share the CSS/fonts and use a GET search form that
  submits to the app (`?q=`).
  CSS 37 KB raw / ~8 KB gzip; JS 39 KB raw / ~13 KB gzip (build output; hashes vary).
  Font stylesheet is 111 KB raw / 30 KB gzip; the browser downloads only Shippori slices
  for glyphs actually on the page (122 slices total, 5.4 MB on disk).
- No UI framework runtime; client is vanilla TypeScript (`site/src/scripts/app.ts`).
- Fonts are fetched at build time by `tools/site_fonts.py` (Google Fonts unicode-range
  slices for self-hosted Shippori Mincho B1 700, under `site/public/fonts/`). No
  third-party request at runtime. Definitions and UI use the platform Japanese gothic
  stack (`"Hiragino Sans", "Hiragino Kaku Gothic ProN", "Yu Gothic", "Noto Sans JP",
  "Noto Sans CJK JP", sans-serif`) with no body webfont download; this replaced a
  3-weight gothic webfont that loaded ~44 slices (~1 MB) on first home view.
- Initial page fetch: HTML + CSS + JS (~25 KB gzip combined) + meta (7.8 KB gzip) + font
  slices on demand + WotD entry chunk (~25 KB gzip avg). Word manifest (25.1 KB gzip) is
  prefetched in parallel; `browse.json` (8.8 KB) only for 拾い読み/tab views.
- Search word query: 1–2 shards (~12–25 KB gzip) + occasional dictionary-form candidates.
- Definition mode: 3.0 MB gzip docs table once per session + bucket files (~15–40 KB per
  query); snippets for the top 12 hits reuse cached entry chunks.

### GitHub Pages constraints

- Raw generated site is ~476 MB (dict ~394 MB, fonts, 2,266 static word pages ~34 MB,
  Yomitan zip 37.5 MiB), under the 1 GB published limit; it compresses well in transit.
  The repository does not store generated data (`site/public/dict/`,
  `site/public/fonts/` and `site/public/supaidex-full.zip` are gitignored).
- Bandwidth soft limit 100 GB/month: page loads and per-query assets are small; a full
  dictionary download is 37.5 MiB (~2,700 downloads before the soft limit), acceptable
  for current traffic; if downloads grow, mirror the same zip on a GitHub Release and
  keep the header CTA pointing at the best mirror. No analytics; shards are immutable
  and cacheable.
- Pages pipeline `.github/workflows/pages.yml`: Python install → fetch pinned source →
  `tools/full_port.py build --date 2026-12-15` → `tools/site_data.py` → copy
  `dist/supaidex-full.zip` to `site/public/supaidex-full.zip` → `tools/site_fonts.py` →
  pnpm install/check/build → upload-pages-artifact → deploy-pages.
  Push to `main` touching `site/`, `supaidex/`, tools, data, or license/notice files
  triggers it (docs-only changes do not redeploy).
- **Live verification (2026-12-15):** GitHub Pages serves gzip on HTML, JSON, CSS and JS
  (`meta.json` 10,085 bytes, word manifest 26,755, word chunk 10,841, WotD entry chunk
  33,539, docs table 3,247,623, fonts CSS 30,415, app CSS 7,990, JS 13,187 on the wire).
  Home transferred 22 resources / ~480 KB: 15 Shippori slices (~350 KB), fonts CSS 30 KB,
  app CSS 8 KB, JS 13 KB, data ~75 KB, HTML ~4 KB. Live word searches measured ~0.32–0.35 s
  end-to-end including the 70 ms input debounce and polling (`食べた`, `taberu`, `かんじ`);
  definition search `果物` ~0.20 s with docs table cached, 385 matches and 12 hydrated
  snippets; entry open loaded same-reading homophones and reading/kanji chips. (The first
  definition search in a fresh session must also download the 3.0 MB gzip docs table.)
- **Repo rename:** GitHub repository, package, CLI, zips, docs and site all use
  `supaidex` / `Supaidex`; live URL is `https://wilsonnet.github.io/supaidex/`.

## SEO

The home page is server-rendered with real content and popular-word links; 2,266 common
entries (word-of-the-day pool + kana-row browse tops) are statically generated at
`/supaidex/word/<seq>/` with full definitions, same-reading/related links, GET search form
and approved footer. Each page and the home carry unique titles/descriptions, canonical
URLs, OG/Twitter cards (`og-image.png` 1200×630), JSON-LD (`WebSite` + `SearchAction`,
`DefinedTermSet`, `DefinedTerm`, `BreadcrumbList`, `WebPage`), `hreflang="ja"`, and
`robots.txt` + `sitemap.xml` (2,267 URLs). Full implementation, selection criteria, audit
results, and owner-side next steps (Search Console submission, backlinks) are in
[`docs/seo.md`](seo.md). Rebuild SEO artifacts with `tools/site_data.py` (writes
`seo.json`) and `pnpm build`; validate unique metadata/sitemap/JSON-LD after changes.

## Toolchain

- Node 24 (Astro 7 requires >=22.23.4), pnpm 11.12.0, TypeScript 6 (Astro check does not
  yet support TypeScript 7).
- Astro 7.5.1, Tailwind CSS 4.3.5 via `@tailwindcss/vite`.
- Python 3.11+ stdlib only for `site_data.py`/`site_fonts.py`.

Local development:

```bash
python -m supaidex.fetch_source
python tools/full_port.py build --date 2026-12-15
python tools/site_data.py
python tools/site_fonts.py
cd site
pnpm install
pnpm dev        # http://127.0.0.1:4321/supaidex/
pnpm check
pnpm build
```

## Validation checklist for site/data changes

- `python -m supaidex.validate dist/supaidex-full.zip --full` → 0 errors.
- `python tools/full_repair.py` → 0 bad senses.
- Data sanity script (or ad hoc): manifest shards sorted/disjoint in UTF-16 key order,
  every real sequence present in both word index and entry chunks, all internal
  `?entry=` links resolve, all `dict/media/` refs exist, postings doc IDs < 211,900.
- `pytest` (seed pipeline).
- `cd site && pnpm check && pnpm build`.
- Browser checks at 1440x900 and 360-390 px: home, search (kanji/kana/romaji/inflected),
  definition search (incl. single-char hint), entry + same-reading, kana-row browse,
  random, back/forward, focus/assist, empty/error states, no horizontal overflow.
- `impeccable detect --json --viewport ...` on home/search/entry pages; keep findings list
  in `docs/site-review.md`.

## Known limitations / next improvements

- Definition search requires 2+ chars per term and loads a 3.0 MB gzip docs table on first
  use; snippets hydrate only top 12 rows (others show none until opened).
- No kanji-detail pages, pitch accent, audio, or handwriting input; data reflects
  Jitendex rows/definitions only.
- Search only matches key prefixes (kanji/kana/reading), not substrings inside headwords;
  kanji-link chips search words starting with that character.
- Entry chunks are raw JSON in the artifact (compressed on the wire by Pages if enabled);
  if Pages stops compressing JSON, switch to pre-gzipped chunks + `DecompressionStream`.
- Single-character top files cap single-char searches at 36 results; refine query for full
  coverage.
- Same-reading list uses one exact-key shard (fast); very long homophone keys share one
  chunk by design and are capped to 6 shown + "読みで検索".
