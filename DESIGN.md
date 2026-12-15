---
name: Supaidex
description: Static Japanese learner's dictionary that reads like a 国語辞典 page with a live fore-edge thumb index.
colors:
  indigo-shell: "#173642"
  indigo-deep: "#0f252e"
  paper: "#edf1eb"
  sheet: "#fbfcf8"
  ink: "#14272f"
  muted: "#4c6066"
  rule: "#c6d1cc"
  rule-strong: "#99aca4"
  vermilion: "#b33d28"
  yamabuki: "#d8a127"
  wakake: "#46745a"
  ai-blue: "#2d5b7a"
  fuji: "#6f5b91"
typography:
  display:
    fontFamily: "Shippori Mincho B1, Hiragino Mincho ProN, Yu Mincho, serif"
    fontSize: "clamp(2.35rem, 6vw, 4rem)"
    fontWeight: 700
    lineHeight: 1.16
    letterSpacing: "0.01em"
  headline:
    fontFamily: "Shippori Mincho B1, Hiragino Mincho ProN, Yu Mincho, serif"
    fontSize: "clamp(1.45rem, 3vw, 2rem)"
    fontWeight: 700
    lineHeight: 1.3
    letterSpacing: "0.01em"
  title:
    fontFamily: "Shippori Mincho B1, Hiragino Mincho ProN, Yu Mincho, serif"
    fontSize: "1.7rem"
    fontWeight: 700
    lineHeight: 1.25
    letterSpacing: "0.01em"
  body:
    fontFamily: "Hiragino Sans, Hiragino Kaku Gothic ProN, Yu Gothic, Noto Sans JP, Noto Sans CJK JP, sans-serif"
    fontSize: "1.04rem"
    fontWeight: 400
    lineHeight: 1.85
    letterSpacing: "0.01em"
  label:
    fontFamily: "Hiragino Sans, Hiragino Kaku Gothic ProN, Yu Gothic, Noto Sans JP, Noto Sans CJK JP, sans-serif"
    fontSize: "0.72rem"
    fontWeight: 500
    lineHeight: 1.5
    letterSpacing: "0.04em"
rounded:
  none: "0px"
  mark: "999px"
spacing:
  xs: "0.25rem"
  sm: "0.5rem"
  md: "1rem"
  lg: "1.5rem"
  xl: "2rem"
components:
  button-primary:
    backgroundColor: "{colors.indigo-shell}"
    textColor: "{colors.sheet}"
    rounded: "{rounded.none}"
    padding: "0.55rem 0.9rem"
    typography: "{typography.label}"
  button-outline:
    backgroundColor: "{colors.sheet}"
    textColor: "{colors.ink}"
    rounded: "{rounded.none}"
    padding: "0.55rem 1.05rem"
    typography: "{typography.label}"
  search-input:
    backgroundColor: "{colors.sheet}"
    textColor: "{colors.ink}"
    rounded: "{rounded.none}"
    padding: "0 0.5rem"
    typography: "{typography.body}"
    height: "4rem"
  mode-active:
    backgroundColor: "{colors.sheet}"
    textColor: "{colors.ink}"
    rounded: "{rounded.none}"
    padding: "0.45rem 1rem"
    typography: "{typography.label}"
  kana-tab:
    backgroundColor: "{colors.ai-blue}"
    textColor: "{colors.sheet}"
    rounded: "{rounded.none}"
    size: "2.5rem"
    typography: "{typography.title}"
  tag-pos:
    backgroundColor: "{colors.indigo-shell}"
    textColor: "{colors.sheet}"
    rounded: "{rounded.none}"
    padding: "0.1rem 0.42rem"
    typography: "{typography.label}"
  entry-sheet:
    backgroundColor: "{colors.sheet}"
    textColor: "{colors.ink}"
    rounded: "{rounded.none}"
  shell-band:
    backgroundColor: "{colors.indigo-shell}"
    textColor: "{colors.sheet}"
    rounded: "{rounded.none}"
---

# Design System: Supaidex

## Overview

**Creative North Star: "The Fore-Edge Index"**

Supaidex borrows its visual world from a physical Japanese 国語辞典: a cool, thin-paper
page dense with Mincho headwords and restrained rules, and the coloured thumb tabs on its
fore edge. The site is a working dictionary first; the world enters through a committed
indigo shell and paper ground, a five-colour kana-row index that visibly protrudes at the
edge of the results sheet, and the typographic contrast between Shippori Mincho B1
headwords and system Japanese gothic definitions.

The default it refuses is Jisho's neutral link list and the generic SaaS search shell. It
also avoids the cream-paper + serif + terracotta look that Japanese-themed sites default
to: the paper is a cool pale celadon-grey, the shell is deep indigo, and the saturated
colour belongs to the kana tabs as functional navigation. There are no rounded cards, no
drop shadows, and no gradients; depth comes from paper/sheet contrast, hairlines, and flat
tinted fields.

**Key Characteristics:**
- Deep indigo masthead/search band and footer enclosing a cool paper ground with a lighter dictionary sheet.
- Ten flat, full-colour kana-row tabs (あ〜わ) that cycle through 藍・若竹・山吹・朱・藤 and protrude when active.
- Shippori Mincho B1 700 for headwords and titles; the platform Japanese gothic stack for definitions, controls, and metadata.
- Hairline rules, square corners, flat tinted boxes, and compact dictionary-row density.
- One authored interaction: the active fore-edge tab and the focus outline on the search box.

## Colors

The palette is a committed two-ground system (indigo shell and paper/sheet) with one
vermilion accent for state and two families of functional colour: the five tab colours and
their quieter tag tints.

### Primary
- **Indigo Shell** (#173642): Masthead, search band background, primary button ground, POS tag fill, and the active-tab outline contrast partner. White sheet text on it has 12.4:1 contrast.
- **Deep Indigo** (#0f252e): Footer ground behind the AI warning and credits.
- **Sheet** (#fbfcf8): The dictionary page itself: search input, result rows, entry surface, form inputs. Ink on sheet is 15.0:1.
- **Paper** (#edf1eb): Page ground around the sheet, fore-edge rail background on mobile, and quiet tint base for extras.
- **Ink** (#14272f): All primary text, headings, and 1px/2px rules. Muted text is #4c6066 (6.4:1 on sheet, 5.8:1 on paper).

### Accent
- **Vermilion** (#b33d28): Sense numbers ①, active-result arrow, back-link hover, and the "via deinflection" tag; used sparingly as the single state accent. Sheet text on vermilion is 5.6:1.

### Tab & Tag Colours
- **Ai Blue** (#2d5b7a): あ/は tabs; xref boxes; reading/kanji explore chips; dictionary links. 7.1:1 with sheet.
- **Wakake** (#46745a): か/ま tabs; form-pri marker; star/tint partner. 5.3:1 with sheet.
- **Yamabuki** (#d8a127): さ/や tabs (with ink text, 6.7:1); search focus outline on indigo; star tags, note/info boxes, example keyword highlight.
- **Fuji** (#6f5b91): な/わ tabs; etymology boxes; wasei badge; form-old marker. 5.7:1 with sheet.
- **Vermilion** (#b33d28): た/ら tabs; antonym boxes; redirect tags.

### Neutral
- **Rule** (#c6d1cc): Hairline borders, table grids, row separators, related-list header rules.
- **Rule Strong** (#99aca4): Decorative arrow icon only; never carries text.

**The Five-Tab Rule.** Saturated colour fields belong to the fore-edge kana tabs (and their small tag echoes). Do not tint the page ground or scatter accent gradients; the shell is indigo, the page is paper, and colour marks position and state.

## Typography

**Display Font:** Shippori Mincho B1 (700), fallback Hiragino Mincho ProN / Yu Mincho / serif.
**Body Font:** System Japanese gothic stack, fallback Hiragino Sans / Yu Gothic / sans-serif.
**Label Font:** System Japanese gothic stack (500/700) at small sizes with tracking; no monospace costume.

**Character:** Mincho gives headwords the authority and calligraphic cut of a printed dictionary; the humanist Gothic keeps definitions, ruby, tags, and controls plain and readable. Ruby is set in 0.72rem Gothic so it never falls below legibility.

### Hierarchy
- **Display** (700, clamp(2.35rem, 6vw, 4rem), 1.16): Entry headword and today's word; the largest element on the page.
- **Headline** (700, clamp(1.45rem, 3vw, 2rem), 1.3): View titles ("今日の言葉", "「食べる」の検索結果").
- **Title** (700, 1.7rem, 1.25): Result-row headwords; 1.55rem on mobile.
- **Body** (400, 1.04rem, 1.85): Definitions, capped at 74ch for a comfortable Japanese measure; examples and extras at 0.84–0.98rem.
- **Label** (500/700, 0.72–0.82rem, 0.04–0.08em tracking): Mode toggle, tags, source links, form labels. Functional text never goes below 11px (0.6875rem); the smallest label is 0.72rem.

**The Headword Rule.** Headwords are always Shippori Mincho B1 700; readings are always the system gothic stack, slightly smaller, muted, and tracked out. Never set a Japanese headword in the sans stack.

## Layout

The site is a single centered column, max-width 1320px, with 16–32px gutters. The shell
is full-bleed indigo: a 64px sticky header (wordmark/nav left, Yomitan download CTA right),
then the search band (input, mode toggle, status, optional example chips). Below it a CSS grid gives the dictionary sheet `minmax(0, 1fr)`
and a 56px fore-edge column on ≥1024px; the sheet has 1px rule borders and 28px inner
padding (16px on mobile). On smaller screens the kana tabs move above the sheet as a
full-width 10-column strip sticky under the header, with 44px-tall targets.

The rhythm is deliberately print-dense: rows are separated by 1px rules, sections by 2px
ink rules, and groups by generous 1.8rem space above. Home stacks today's word, 拾い読み
picks, and a two-column about block; entry view stacks head, sense groups, explore block,
and AI note. Result rows are three-column on ≥640px (headword 8–12.5rem / definition /
arrow) and stacked on mobile.

## Elevation & Depth

No shadows. Surfaces are flat. Depth is conveyed by the paper (#edf1eb) versus sheet
(#fbfcf8) contrast, 1px rule borders, 2px ink section rules, and flat tinted boxes
(yamabuki/ai-blue/fuji/vermilion mixed into the sheet at 5–12%). The only elevation-like
motion is the active fore-edge tab protruding beyond the sheet edge and the 3px yamabuki
focus outline on the search box.

## Shapes

Everything is square: 0px radius on buttons, inputs, tabs, result rows, sheets, boxes,
tables, and tags. The single exception is the circular form-table legend mark (999px)
used for △/✕/古/旧/▽/◇ symbols. Borders are 1px rules; section top/bottom rules are 2px ink.
No side-stripe boxes, no angled cuts, no geometric masks.

## Components

### Header and Yomitan download
- **Shape:** 64px sticky indigo band; Shippori Mincho wordmark + 日本語 国語辞典 subtitle left; secondary links (今日の言葉, おまかせ, GitHub at ≥1024px) inline; flat sheet download block at the far right (48px tall ≥640px, 44px touch target below).
- **Download CTA:** Sheet ground with ink text, 1px sheet border, 0px radius — no new saturated field. Two-line copy "Yomitan 用" (0.72rem, muted, 600) + "辞書をダウンロード" (0.84rem, 700) with a 17px stroke download icon at ≥640px; icon + 辞書 below 640px. Links to `/supaidex/supaidex-full.zip` with `download`, `type="application/zip"`, and full aria-label/title (ZIP, 約38 MB).
- **States:** Hover shifts the block to paper ground and nudges the download icon down 1px; focus-visible uses the yamabuki outline; the CTA keeps 6.4:1+ text contrast. Secondary link labels hide under 768px and GitHub hides under 1024px so the CTA never crowds the wordmark, down to 320px.

### Search field
- **Shape:** Full-width rectangular sheet inside the indigo band, 3.5rem tall (4rem ≥640px), 1px sheet/35 border, 0px radius.
- **Contents:** Search icon, large input (1.02rem → 1.28rem), clear button when non-empty; placeholder uses full muted #4c6066 (6.4:1).
- **Focus:** `.search-box:focus-within` switches border to sheet and adds a 3px yamabuki outline at 2px offset; focusing also reveals a compact example-chip row (`食べる`, `taberu`, `果物`, `天気`, `ありがとう`) with a note that inflections and romaji return to dictionary form.

### Mode switch
- **Shape:** Two flat rectangular buttons in a 1px sheet/30 group; 語句 / 定義.
- **State:** Inactive text sheet/76 on indigo; active is sheet ground with ink text (`aria-pressed`). Hover brightens text only.

### Fore-edge tabs (signature component)
- **Shape:** Ten equal flat colour blocks, square, Mincho kana at 1.08rem (1.12rem desktop), 44px tall on mobile in a 10-column grid; desktop is a vertical stack of 40×42px tabs aligned right.
- **Colours:** あ/は ai-blue, か/ま wakake, さ/や yamabuki with ink text, た/ら vermilion, な/わ fuji; all other tabs carry #fbfcf8 text.
- **State:** Hover brightness 0.94; active `aria-current="true"` protrudes (width 50px, shifted −10px on desktop) with 2px ink outline; mobile active lifts 2px with outline. Labels carry row name and word count for assistive tech. Clicking opens the 24-word row browse view.

### Result row
- **Shape:** Full-width link row separated by hairline rule; 3-column desktop grid, stacked mobile; no card background at rest.
- **Type:** Mincho headword (1.55rem mobile / 1.7rem desktop), muted reading 0.82rem, compact tag row, definition snippet 0.92rem line-height 1.72, right arrow.
- **States:** Hover adds a 5% indigo tint and shifts the arrow 3px right in vermilion; focus-visible uses currentColor 2px outline at 3px offset. Definition results hydrate snippets for the top 12 rows.

### Tags
- **Shape:** Square 0.7rem/500 label with 0.1rem × 0.42rem padding; 1px borders.
- **Variants:** POS = indigo fill/sheet text; misc = yamabuki 18% tint; field = ai-blue 8% tint; dialect = wakake 8% tint; star = yamabuki 34% tint with #6b4700 text; redirect/antonym = vermilion tint; via = vermilion fill; plain flag = muted outline.

### Entry page
- **Head:** Mincho term clamp 2.35–4rem, reading 0.98rem tracked 0.08em, flat flags, variant list, copy-link button.
- **Senses:** 2rem numbering column with vermilion Mincho markers, body capped at 74ch; defs as hanging-dot list at 1.04rem/1.85; dotted separators between senses.
- **Extras:** Full-border boxes (never a single side bar): notes/info yamabuki tint, etymology fuji tint, xref ai-blue tint, antonym vermilion tint, examples sheet ground with 1px rule, keyword `kw` yamabuki 28% highlight, ruby 0.72rem, paraphrase separated by dotted rule with 0.72rem label.
- **Forms table:** Full 1px rule grid on sheet; Mincho headers on paper tint; circular 1.5rem legend marks (wakake △, vermilion ✕, ai-blue 古, fuji 旧, yamabuki ▽, outlined ◇) with aria-labels from source titles.
- **Attribution:** Right-aligned 0.72rem muted footer with underline links.

### Explore block
- **Shape:** Top 2px ink rule; title "この言葉から広がる" in Mincho 1.3rem; flat square explore chips (ai-blue tint/border, 0.74rem) for reading and kanji search; related list reuses result rows with a 1px rule header showing count and "読みで検索 →"; outline random button at the end.
- **Behavior:** Same-reading list loads from one exact-key shard asynchronously and never blocks the entry.

### Home picks, popular words, footer, states
- **Home picks:** "拾い読み" heading in Mincho 1.3rem with hairline rule; six daily result rows from browse data, linked to static `/word/<seq>/` pages.
- **Popular words:** "主な言葉/ほかの言葉" hairline section with flat square paper-tint chips (Mincho term 0.98rem + muted reading 0.72rem); hovering shows an ai-blue border and 7% tint. Every static entry page carries 12 popular links for crawl paths and browsing.
- **Static entry pages:** SSR copy of the entry view shares the same shell, search band (GET form to `/supaidex/`), breadcrumb, kana tabs, entry body, explore block and footer without JS; only the interactive home/search shell loads the 13 KB JS module.
- **Footer:** Deep indigo band; AI warning in yamabuki-tinted full-border box, three-column credits and links in sheet/80 at 0.74rem.
- **States:** Loading uses a pulsing vermilion dot and muted text; empty states are left-aligned max 44rem blocks with Mincho title, muted explanation, and outline actions; errors include retry and home.

## Do's and Don'ts

### Do:
- **Do** keep the page on cool paper #edf1eb with a lighter sheet #fbfcf8 and an indigo #173642 shell; put the primary reading material on the sheet.
- **Do** keep all corners at 0px; use 1px #c6d1cc rules and 2px ink section rules for structure.
- **Do** set every headword in Shippori Mincho B1 700 and every control/definition in the system Japanese gothic stack.
- **Do** keep functional text at ≥11px (0.72rem is the label floor) and preserve 4.5:1 contrast for muted/placeholder text.
- **Do** use the five tab colours only on the kana tabs and their small tag/box echoes; let the active tab protrude and outline in ink.
- **Do** cap reading measure at ~74ch and keep mobile free of horizontal overflow at 360px.
- **Do** keep the AI-generated warning visible in the footer and on every entry, with Jitendex/JMdict/Tatoeba attribution intact.
- **Do** reveal the example-chip row on search focus and keep `/` and Escape working as keyboard accelerators.
- **Do** keep the Yomitan download CTA visible in the sticky header on home and static entry pages at every width; it is the primary conversion action.

### Don't:
- **Don't** add rounded cards, drop shadows, gradients, glass blur, or coloured glow halos.
- **Don't** use a one-sided border bar on boxes; use full borders and flat tints.
- **Don't** use stock emoji or Unicode glyphs as UI icons; use the inline stroke SVGs (search, clear, book, dice, copy, arrow, external).
- **Don't** use warm cream paper or terracotta as the dominant palette; the ground is cool celadon-grey and the accent is a precise vermilion.
- **Don't** set Japanese headwords in sans, or drop ruby/labels below legible sizes.
- **Don't** turn the fore-edge tabs into decorative pills or hide them on mobile; they are the signature navigation.
- **Don't** fabricate definitions, counts, or attribution in UI copy; all numbers come from `dict/meta.json` or the build.
