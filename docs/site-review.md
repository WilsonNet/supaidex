# Supaidex site review (critique, audit, detector, finish review)

Reviewed surface: the static dictionary app at `/supaidex/` (`site/`), built from
`tools/site_data.py` + `tools/site_fonts.py`. Product truth: `PRODUCT.md`. Visual system:
`DESIGN.md` + `.impeccable/design.json`. Direction contract:
`.impeccable/surfaces/site-src-pages-index-astro.md`.

This record replaces any external critique/audit account; findings and verdicts are kept
as markdown so future agents can act on them.

## Finish review

**Disposition: ship** (at the scope of the checks below; degraded inline pass because the
harness has no shipped `impeccable-finish-reviewer` subagent — the build thread stepped
through the contract and evidence checks below instead).

- **Persistence:** `PRODUCT.md` exists; code-led build (Operate surface, no comp round);
  `DESIGN.md` and `.impeccable/design.json` written from the built system.
- **Seed:** FORM carries `seed:96535566696a4f5b`, corroborated on this machine
  (`impeccable concept-seed --check-seed seed:96535566696a4f5b` → `SEED KNOWN`). Raw seed
  key never appears in shipped HTML/JS/CSS.
- **First-viewport command:** all checks pass at 1440x900 and 390x844:
  - thesis `#view .entry-term` 100% in viewport
  - primary action `#search-input` wholly inside viewport and answers a click (assist row
    appears on focus)
  - longest empty stretch 104px desktop / 94px mobile
  - captures saved in `.impeccable/review/desktop.png`, `mobile.png`.
- **Detector (`impeccable detect`):** home/search/entry/definition at desktop + mobile
  and changed source files report **0 findings** after the fixes listed below. Earlier
  URL run reported 7 warnings (undersized labels/ruby and one placeholder contrast);
  fixed.
- **Contract promises:**
  - *Thesis / first viewport:* indigo shell + search band, paper dictionary sheet with
    today's word in Mincho, live fore-edge tabs with active row protruding; no marketing
    hero. Desktop and mobile verified visually.
  - *World:* cool paper, indigo shell, five flat tab colours (藍 #2d5b7a, 若竹 #46745a,
    山吹 #d8a127, 朱 #b33d28, 藤 #6f5b91), Shippori Mincho B1 + platform Japanese gothic stack,
    hairlines, square corners, no shadows/gradients/rounded cards.
  - *Story:* search → ranked dictionary rows → entry senses/examples/xrefs → same-reading
    homophones and kanji/reading chips → tabs/home picks/random keep browsing. All
    actions are present and working.
  - *Challenger keeps:* hairline tabular rows, flat colour-field tabs, visible alignment
    rules/tabular numerals, saturated colour reserved for tab/wayfinding state, active
    row focus, compact pinned metadata (facts/readings).
- **Truth:** counts and revision come from `dict/meta.json`; AI-generated warning and
  CC BY-SA / Jitendex / JMdict / Tatoeba attribution are present globally and on entries;
  no fabricated claims, no analytics, no third-party runtime requests (fonts self-hosted).
- **Craft floor:** no kickers/eyebrows, no hard offset shadows, no glyph/emoji UI icons
  (inline stroke SVGs), no gradient text, no side-stripe boxes on extras, no system
  display stack for headwords (self-hosted font slices), functional text ≥11px,
  placeholder/muted contrast ≥4.5:1.

## What was checked

### Functional (local dev + deployed checks)

- Word search: `食べる` → 食べる, 食べるラー油; prefix `たべ` finds たべもの屋/食べる/
  食べ物/食べ歩き/食べ過ぎる; redirects (`譯名` → 訳名) carry the 転送 tag and open the
  target sequence.
- Deinflection: `食べた→食べる` (た形), `書いた→書く`, `行った→行う/行く`, `高かった→
  高い`, `静かだった→静か`, `読んで→読む`, `話して→話す`, `来た→来た + 来る`,
  `した→下/舌 + する`, `買わない→買う`, `食べます→食べる`, `書けば→書く`,
  `食べよう→食べる`, `食べられる→食べられる + 食べる`, `書ける→書く`.
- Romaji: `taberu→たべる`, `gakkou→がっこう`, `kanji→かんじ`, `toukyou→とうきょう`,
  `maccha→まっちゃ`, `konnichiwa→こんにちわ` (mapped via Hepburn converter; 新宿 is not
  in the pinned Jitendex source, so `shinjuku` correctly returns no match).
- Definition search: `果物` → 385 matches, top 40 rendered, top 12 snippets hydrated;
  single-character query shows the 2+ character hint; space-separated tokens ANDed.
- Entry view: xref click navigation (`その場逃れ` → `その場しのぎ`), browser history
  returns to the previous entry; back-link label follows search/browse/home context;
  same-reading list (掲示/けいじ → 9 homophones, top 6 shown); reading/kanji chips;
  copy-link button; forms table markers carry `role="img"` + `aria-label`; graphics
  media resolve (214 media refs, 0 missing); internal `?entry=` links 28,534 refs,
  0 missing; all 211,900 real sequences present in both word index and entry chunks.
- Browsing: kana tab や opens や行のことば (24 rows, active tab や, URL `?row=や`);
  random おまかせ opens an entry and preserves return context; home 拾い読み loaded 6
  daily picks; default home shows 今日の言葉 for the day.
- Keyboard/input: `/` focuses search; focus/click shows example chips (`食べる`, `taberu`,
  `果物`, `天気`, `ありがとう`); clicking `taberu` runs romaji search; Escape clears and
  returns home; IME composition events guarded; invalid entry seq shows the not-found
  state with back link (no failed-fetch error).
- Mobile: 360px viewport has `scrollWidth 349 <= 360`; tabs are 44px tall, ≥36px wide;
  header actions stay on one line; search placeholder fits; entry results/explore lists
  stack cleanly.
- Data validation script: word manifest 1,895 chunks sorted/disjoint in UTF-16 order,
  663,399 entries = meta count; all 211,900 sequences in entries/chunks; top files 204
  valid; postings 4,146,846 ids ≤ 211,899; docs arrays equal length 211,900; media refs
  exist; `pytest` 19 passed; full zip validator 0 errors; `full_repair` 0 bad senses.

### Accessibility & contrast (computed)

| Pair | Ratio |
| --- | ---: |
| ink on sheet | 14.98 |
| ink on paper | 13.51 |
| muted on sheet | 6.42 |
| muted on paper | 5.79 |
| sheet on indigo | 12.41 |
| sheet/76 on indigo | 7.54 |
| sheet on indigo-deep | 15.39 |
| sheet on vermilion | 5.64 |
| ink on yamabuki | 6.65 |
| sheet on wakake (#46745a) | 5.3 |
| sheet on ai-blue | 7.05 |
| sheet on fuji | 5.69 |
| ai-blue on sheet | 7.05 |
| vermilion on sheet | 5.64 |
| star text on yamabuki tint | 6.84 |

- Text floor: labels/notes/ruby/para-label/source/figcaption raised to 0.72rem
  (11.5px); header Japanese subtitle 12px; no functional text below 11px.
- Semantic landmarks (`header`, `nav`, `search`, `main`, `aside`, `footer`, `article`),
  heading hierarchy, `aria-current` tabs, `aria-pressed` mode buttons, `aria-busy`,
  `role=status` live announcements, skip link, `lang="ja"` on Japanese content,
  reduced-motion CSS.

### Detector before/after

Initial `impeccable detect --json --viewport ... http://127.0.0.1:4321/supaidex/` found
7 warnings: functional text 10.88px (header subtitle) and 9.09px (ruby), 10.88px
(言い換え label), and placeholder contrast 4.0:1. Fixed by enlarging those labels/ruby and
using full `--color-muted` for the placeholder. One entry-page warning (`related-count`
2.3:1 on rule-strong) was fixed with muted text. Final URL pass: 0 findings on home,
home-mobile, search, search-mobile, entry, entry-mobile, def; file pass: 0 findings.

### Critique and fixes applied during the build

1. **Mobile header wrapped おまかせ vertically** and long placeholder truncated on 390px:
   added nowrap/compact padding, shortened SSR placeholder and set desktop example text
   via media-query listener.
2. **Definition results were bare word rows**: added POS flags from docs metadata and
   lazy snippet hydration for the top 12 rows via cached entry chunks; later rows no
   longer show an infinite "読み込み中…" placeholder.
3. **Engagement gaps:** added focus example chips, home 拾い読み daily picks, entry
   "この言葉から広がる" block (same-reading homophones from one exact-key shard + reading/
   kanji search chips + random), and おまかせ in the WotD row and entry explore block.
4. **Deinflection noise:** removed a generic e-row imperative rule that turned prefix
   `たべ` into `たぶ`; guarded empty-stem す/する candidates; fixed で te-form
   (`読んで→読む`); added POS fallback for な-adjectives (`静かだった→静か`); high-confidence
   forms run even when an exact headword exists so `来た→来る` and `した→する` appear while
   low-confidence candidates stay skipped for speed.
5. **Romaji converter overrode し/ち/じ with small-kana digraphs** (`kanji→かんじぃ`):
   skipped the `i` slot in digraph loop; `kanji/gakkou/maccha` now convert correctly.
6. **Invalid entry sequence hit a fetch error** instead of the not-found state: added
   `entryBuckets` to meta and return null for absent buckets.
7. **Readability:** capped definition/entry/sense/result measure (~72–78ch); fixed
   related-count contrast; removed all unused shadow wording; kept functional copy honest.
8. **Search input click dead-action check:** focusing/clicking search now reveals a compact
   example-chip assist row (useful + first-viewport tool passes "answers a click").

### SEO audit (2026-12-15)

Implemented on top of the existing site; full record in [`docs/seo.md`](seo.md).

- **Static pages:** `tools/site_data.py` now emits `site/public/dict/seo.json` for 2,266
  common sequences (word-of-the-day pool + kana-row browse top entries); Astro generates
  `/supaidex/word/<seq>/index.html` with full entry HTML, same-reading/other-popular
  links, breadcrumb, GET search form, footer/AI warning, no JS dependency. Astro build:
  2,267 pages in ~3.7 s locally; word pages 33.5 MB raw.
- **SSR home:** real `<h1>`, intro, feature list, 20 popular-word static links, stats,
  noscript note. JS app still hydrates and adds the same 主な言葉 links/picks (verified
  live-local: 20 popular links, 6 picks pointing to `/supaidex/word/<seq>/`, no SSR
  fallback left after boot).
- **Metadata:** unique titles/descriptions for all 2,266 entries (0 duplicate titles/
  descriptions; all descriptions 40–160 chars), canonical per page, robots index/follow,
  hreflang ja, Open Graph/Twitter cards with `og-image.png` (1200×630, 107 KB).
- **Structured data:** JSON-LD parses on every page (`WebPage`, `DefinedTerm`,
  `BreadcrumbList`, `WebSite` on entries; `WebSite` + `SearchAction` + `DefinedTermSet`
  on home).
- **Crawl:** `robots.txt` + `sitemap.xml` (2,267 unique URLs, home first, lastmod
  `2026-12-15`); 0 links to missing static pages; 0 missing media; all xref/media URLs
  rewritten to `/supaidex/` paths (checked 406 xref-bearing entries and 2 media-bearing
  entries plus full regex scan of built pages).
- **Detector:** 0 findings on home 1440/390, static entry 1440/390 after capping
  `.entry-ai-note` at 78ch and tightening description text.
- **Live verified (commit `ece54e9`):** robots/text, sitemap gzip (2,267 URLs), OG image
  PNG, static entry gzip HTML with canonical/JSON-LD/title, home SSR head + WebSite/
  SearchAction; live app home popular links/picks and `食べた→食べる` search work.

### Yomitan download CTA (2026-12-15)

The downloadable dictionary was absent from the site chrome; added as the primary header
action while keeping the fore-edge dictionary world.

- **Design:** flat sheet block on the indigo header, same ground/border language as the
  search box and active mode button; no new saturated colour (Five-Tab Rule intact).
  Two-line label `Yomitan 用` (0.72rem muted, 600) + `辞書をダウンロード` (0.84rem, 700)
  with stroke download icon; compact `辞書` + icon below 640px. 48px tall ≥640px,
  44px touch target below; hover shifts to paper and nudges icon 1px, focus uses yamabuki
  outline. Truthful aria-label/title include ZIP and 約38 MB.
- **Target:** `/supaidex/supaidex-full.zip`, staged by `.github/workflows/pages.yml` from
  the same `dist/supaidex-full.zip` build used for site data (`download`,
  `type="application/zip"`; local preview HEAD: 200, `application/zip`,
  39,287,863 bytes). Present on home and all 2,266 static entry pages.
- **Responsive:** secondary nav labels hide below 768px (icon-only) and GitHub hides below
  1024px so the CTA keeps its size without crowding the wordmark. Screenshots reviewed at
  1440, 1024, 768, 390, 360 and 320px: no horizontal overflow; header stays 64px; CTA
  remains the largest header control (182×48 desktop, ~81×44 mobile).
- **Detector:** 0 findings on home and static entry (`word/1204810`) at 1440 and 390, plus
  entry at 768. `pnpm check` 0 errors; build 2,267 pages.
- **Live check:** local preview HEAD serves the staged zip as `application/zip`,
  39,287,863 bytes; header CTA present on all 2,267 built HTML pages.

### Performance notes (live, 2026-12-15)

- Initial site JS 39 KB raw / 13 KB gzip; CSS 37 KB raw / 8 KB gzip; HTML ~4 KB gzip.
- Data chunks: word avg 11.3 KB gzip (max 15.4 KB); entry avg 25 KB gzip (p95 33.5 KB,
  max 208 KB); posting buckets avg 14.8 KB gzip (max 41.7 KB); meta ~10 KB gzip on Pages;
  word manifest 26.8 KB gzip; browse ~9 KB gzip; docs table 3.0 MB gzip lazy.
- Shippori Mincho B1 700 self-hosted as 122 unicode-range slices (5.4 MB on disk;
  stylesheet 111 KB raw / 30 KB gzip; only slices for glyphs on the page load). Home
  loaded 15 slices (~350 KB encoded); the earlier 3-weight gothic webfont loaded ~44
  slices (~1 MB) on first home view and was removed in favor of the platform Japanese
  gothic stack for body/UI.
- GitHub Pages confirmed `content-encoding: gzip` for HTML, JSON, CSS and JS. Live home
  first load: 22 resources, ~480 KB total. Live word search (`食べた`, `taberu`, `かんじ`)
  ≈0.32–0.35 s including the 70 ms input debounce/polling; `果物` definition search
  ≈0.20 s with cached docs table, 385 matches, 12 hydrated snippets.
- No third-party requests at runtime (fonts self-hosted; no analytics).

### Deployment notes

- Repo renamed to `WilsonNet/supaidex`; Pages enabled with `build_type=workflow` via the
  GitHub API; workflow run deploys `site/dist`.
- First deploy job failed once with a transient GitHub OIDC 503 ("Failed to get ID
  Token"); `gh run rerun --failed` succeeded. Treat that as an infrastructure retry, not a
  workflow bug.
- Local checkout is renamed to `/Users/wilsonneto/www/supaidex`; GitHub repo name,
  package, CLI, zip filenames, docs and links are all `supaidex` / `Supaidex`.

### Remaining limits (not blocking ship)

- Definition mode's 3.0 MB gzip docs table loads once on first use; acceptable for a
  secondary mode, could be sharded further if mobile analytics show pain.
- Definition snippets only hydrate top 12 rows; rows 13–40 show headword/reading/tags.
- No kanji detail, audio, pitch accent, or handwriting input in this surface.
- GitHub Pages gzip behavior for `.json` was verified live (see deployment notes); if
  Pages ever serves uncompressed JSON, pre-gzip shards + DecompressionStream is the
  fallback.
- Local checkout directory rename (`agentdex` → `supaidex`) is done at the end of the
  session; GitHub repo is `WilsonNet/supaidex`.
