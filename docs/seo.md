# SEO (search engine optimization) for the Supaidex site

Scope: `https://wilsonnet.github.io/supaidex/` (GitHub Pages, static Astro 7 + Tailwind 4).
This page records what the site ships for crawlability, metadata, structured data,
internal linking, and what still depends on the site owner outside the repo.

## What is implemented

### 1. Static, crawlable dictionary entry pages (2,266 pages)

`tools/site_data.py` builds `site/public/dict/seo.json` from data it already has in
memory. The static page set is the union of:

- the 2,048-word word-of-the-day/random pool (common `★`/score-200 entries with valid
  reading, short definition, and kana row), and
- every kana-row browse top entry (24 × 10 rows) → **2,266 unique sequences**.

Astro generates one static HTML page per sequence at `/word/<sequence>/`
(`site/src/pages/word/[seq].astro`), e.g. `/supaidex/word/1204810/` (柿). Each page:

- is server-rendered with the full entry: headword, reading, flags, variants, senses,
  definitions, notes, examples with ruby, xrefs/antonyms, forms tables, entry
  attribution, same-reading entries with links, 12 "ほかの言葉" popular-word links,
  5 kana-row links, a GET search form (`action="/supaidex/"`), and a breadcrumb;
- rewrites relative dictionary links (`?entry=`, `?q=`) and media
  (`dict/media/...`) to `/supaidex/` paths; xrefs whose target is also in the static set
  link directly to `/supaidex/word/<seq>/` (28.5k xref refs checked, 0 missing);
- works without JavaScript; the search box navigates to the interactive app;
- keeps the shared indigo shell, paper sheet, fore-edge kana tabs (active row set from the
  reading), AI warning and license attribution.

Why not all 211,900 entries? GitHub Pages allows ~1 GB per published site and build
time matters. 2,266 static pages cost ~33.5 MB raw / under 40 MB on disk with entries
selected for search demand/commonness; the artifact stays well under the limit and the
build takes ~4 s. All remaining entries remain searchable in the interactive app and open
via `?entry=<seq>`. To expand coverage, change `POOL_SIZE`/`BROWSE_PER_ROW` or the
selection rule in `tools/site_data.py` (`seo_sequences`), then rebuild and re-check size.

### 2. Server-rendered home page + enhanced app

`site/src/pages/index.astro` now contains real `<h1>`/intro/feature list/popular-word
links in the initial HTML instead of an empty loading box. Visitors with JavaScript get
the same interactive app (search, today's word, picks, random, etc.); crawlers and no-JS
visitors see a useful page. The JS home view adds the same "主な言葉" list (20 static
links), picks link directly to static `/word/<seq>/` pages, and the app keeps working
with query URLs (`?q=`, `?mode=def`, `?row=`, `?entry=`). The static shell sets
`<meta name="site-base" content="/supaidex/">` for canonical links.

### 3. Metadata and social cards

`site/src/components/SiteHead.astro` emits one consistent head per page:

- `<title>`: home `Supaidex — 日本語 国語辞典｜無料で引ける学習辞典`; entries
  `〈term〉（〈reading〉）の意味・読み方・例文|解説 | Supaidex 国語辞典` (例文 only when
  the entry actually has an example).
- `<meta name="description">`: unique per page, ~120 Japanese chars or less, using the
  headword, reading, POS, and first definition; truncated cleanly if needed.
- `<link rel="canonical">` absolute on every page; query-string app URLs canonicalize to
  home (`https://wilsonnet.github.io/supaidex/`).
- `robots`: `index, follow, max-image-preview:large`; `hreflang="ja"` self-reference.
- Open Graph (`og:site_name`, `og:locale=ja_JP`, `og:type=website|article`, title,
  description, url, image 1200×630, image alt) and Twitter `summary_large_image`.
- `site/public/og-image.png` (1200×630, brand + fore-edge tabs + sample entry), served at
  `/supaidex/og-image.png` and referenced by absolute URL.
- favicon SVG and self-hosted Shippori Mincho / font CSS.

### 4. Structured data (JSON-LD)

All JSON-LD is generated at build time and parses cleanly:

- Home: `WebSite` with `SearchAction` (`target: https://wilsonnet.github.io/supaidex/?q={search_term_string}`,
  `query-input: required name=search_term_string`), `inLanguage: ja`, plus a
  `DefinedTermSet` for Supaidex 国語辞典.
- Entry pages: `@graph` with `WebPage` (url, name, description, `isPartOf` WebSite,
  `breadcrumb`, `mainEntity`), `DefinedTerm` (name, alternateName reading,
  description, `inDefinedTermSet` DefinedTermSet, url), `BreadcrumbList` (home → term),
  and `WebSite`.
- No fake ratings, prices, reviews, or claims; the AI-generated nature is stated in copy,
  meta descriptions, and footer.

### 5. robots.txt, sitemap.xml, internal links

- `site/public/robots.txt`: allows all, points to
  `https://wilsonnet.github.io/supaidex/sitemap.xml`.
- `site/src/pages/sitemap.xml.ts` generates `sitemap.xml` at build with **2,267 URLs**
  (home + 2,266 static entries), unique absolute `<loc>` URLs, `lastmod` from the data
  revision (`2026-12-15`), home `daily` priority 1.0, entries `monthly` 0.6. Served at
  `/supaidex/sitemap.xml`.
- Internal link graph: home SSR + JS "主な言葉" links (20), home picks static links,
  every static entry → 12 other popular words, breadcrumb home, same-reading entries
  (static when available, app query otherwise), xrefs/antonyms, reading/kanji search
  chips, 10 kana-row links. 0 links to missing static pages; 0 missing media.
- Static pages avoid JS-only content; the SPA canonicalizes to home so query variants do
  not compete as duplicate content.

### 6. Technical / performance / trust signals

- Static Astro output with tiny HTML (~15 KB raw per entry), compressed by GitHub Pages
  for HTML/CSS/JS/JSON; no third-party scripts or runtime font requests; no analytics.
- Responsive layout at 360–1440 px; custom 404 handled by GitHub Pages (no soft-404 index
  page); one `<h1>` per page; semantic landmarks and `lang="ja"`.
- AI-generated warning appears in the global footer and each entry; Jitendex/JMdict/
  Tatoeba/Tatoeba-source attribution and CC BY-SA 4.0 license links are present; low-trust
  AI content is a known external SEO risk that only review/authority fixes over time.

## Build / audit commands

```bash
python tools/site_data.py                 # writes public/dict/seo.json (2266 entries)
python tools/site_fonts.py
cd site && pnpm check && pnpm build       # emits dist/word/<seq>/index.html, sitemap.xml
# Preview locally at http://127.0.0.1:4321/supaidex/
node node_modules/astro/bin/astro.mjs preview --host 127.0.0.1 --port 4321
```

Validation performed on the built site (script checks, 2026-12-15):

- 2,266 static entry pages; **2,266 unique titles, 2,266 unique descriptions**; all
  descriptions 54–99 chars after description tightening.
- Every page has one canonical matching `https://wilsonnet.github.io/supaidex/word/<seq>/`,
  `lang="ja"`, exactly one `<h1>`, one valid JSON-LD block with
  `{WebPage, DefinedTerm, BreadcrumbList, WebSite}`, and 12 other-popular links.
- 0 links to missing static pages; 0 missing `dict/media/` files; static pages rewrite no
  relative `?entry=`/`?q=`/`dict/media/` URLs.
- Home: 1 `<h1>`, canonical home, 20 static popular links, valid JSON-LD with
  `WebSite` + `SearchAction`, `DefinedTermSet`.
- `sitemap.xml`: 2,267 URLs, all unique, first URL home; `robots.txt` references it;
  `og-image.png` 1200×630 exists (107 KB).
- `impeccable detect`: 0 findings on home (1440/390) and static entry (1440/390) after
  adding a 78ch cap on the entry AI note.
- Live after deploy (2026-12-15, commit `ece54e9`): `/supaidex/robots.txt` 200
  `text/plain` (82 B); `/supaidex/sitemap.xml` 200 gzip (2,267 URLs);
  `/supaidex/og-image.png` 200 `image/png` (107,244 B); `/supaidex/word/1204810/` 200
  gzip HTML (5,298 B) with unique title/description, canonical, `DefinedTerm` JSON-LD
  and `<h1>柿</h1>`; home SSR HTML has title, canonical, `WebSite`/`SearchAction` and
  intro `<h1>`. Live app home renders 20 popular static links, static picks, and
  `食べた` → 食べる search results.

## Outside the repo (owner actions)

1. Verify the property in Google Search Console (and Bing Webmaster Tools) and submit
   `https://wilsonnet.github.io/supaidex/sitemap.xml`; monitor Pages indexing, coverage,
   and Core Web Vitals.
2. Earn real backlinks/mentions (dictionary lists, learner communities, tool READMEs) —
   technical SEO cannot substitute for authority, especially for AI-generated content.
3. If a custom domain is added later, update `SITE_ORIGIN`, `BASE_PATH` in
   `site/src/lib/dictionary.ts`, `site/public/robots.txt`, and `site/astro.config.mjs`;
   then regenerate and rebuild (canonical/sitemap/OG URLs follow those constants).
4. Optional next SEO steps (not shipped): static pages for additional high-demand words,
   static kana/definition landing pages, JSON-LD `Dataset` for downloads, per-entry
   modified timestamps, or Search Console API reporting.
