# Review — function words, generated batch-001 / batch-002

Date: 2026-12-14
Scope: 21 entries, 133 senses. Checked against `STYLE_GUIDE.md`, `docs/generation-prompt.md`, and the source entry with the same `sequence`.

## Provenance (2 high)

The generated files predate the current batch cut (`data/generated/batch-001.json` 11:05, `batch-002.json` 11:04; current `data/batches/*.json` 11:17). Their batch names are stale: neither file contains an entry from the same-numbered source batch.

- `data/generated/batch-001.json:file — high — 12 entries (の, に, て, は×2, が×2, を, で×3, し) come from source batches 060/072/013/036/071/076/077/017; zero sequence overlap with current batch-001 (する, いる, なる, こと, この, …). — Rename to the actual batch numbers, or regenerate from the current batch-001; do not merge these as batch-001 without reconciling the cut.
- `data/generated/batch-002.json:file — high — 9 entries (と×2, な, ない×2, も, だ×2, か) come from batches 066/010/001/074/076/068; zero sequence overlap with current batch-002 (他, 時代, 持つ, …). — Same fix.
- The entries are still reviewable because every `sequence` exists in the current source. Only the batch assignment is stale. All 21 entries are already present in `data/definitions.json` with identical content; future regeneration of batches 060/066/etc. would duplicate these sequences (merge keeps the first and warns).

## High (9 entry findings)

- `batch-001.json:が:1` (seq 2872273) — high — Definition says 九州地方, but source tag `tsb` is Tosa (土佐, 高知/四国); the example 「これは俺が本だ」 is Tosa-ben. — Change to 土佐（高知）の方言 and fix the paraphrase.
- `batch-001.json:が:4` (seq 2028930) — high — Example 「兄が来て、弟も来た。」 uses subject が + て, not the clause-linking “and” が being defined. — Use a sentence with conjunctive が, e.g. 「彼は来たが、すぐ帰った。」
- `batch-001.json:て:6` (seq 2086960) — high — Definition says “人から聞いた話” (hearsay), but source is “says that” (abbr. と言っている); example and paraphrase say “he says”, not “I heard”. — “人が言っていることをそのまま伝える助詞。”
- `batch-001.json:に:25` (seq 2028990) — high — New example 「雪が降るに、電車が遅れる。」 is not natural modern Japanese; this causal に is a literary/archaic pattern. — Replace it with a natural set phrase from the source sense, or mark 古い言い方; do not invent an ungrammatical sentence.
- `batch-001.json:ない:1` (seq 2257550) — high — Says ない attaches to the dictionary form; it attaches to the 未然形 (行か+ない; する→しない; 来る→こない). — “動詞の未然形に付き、打ち消しを表す助動詞。”
- `batch-002.json:と:13` (seq 1008490) — high — Example 「きっと雨が降ると思う。」 has the full と+思う, not the ellipsis where 思う is omitted; it does not illustrate the sense. — Use 「きっと雨が降ると。」 and paraphrase the trailing と.
- `batch-002.json:だ:1` (seq 2654250) — high — Source example 「３人にはこの食事で十分だ。」 is the copula だ, not the past/completive auxiliary だ. — Replace with a 連濁 past example (「昨日、本を読んだ。」) or add a note; flag the source example.
- `batch-002.json:だ:2` (seq 2654250) — high — Example 「そろそろ帰るだよ。」 is nonstandard/dialectal; the sense is a mild imperative だ, but the note does not mark register. — Mark 方言/古い言い方 and use an appropriate example.
- `batch-002.json:で:1` (seq 2654270) — high — Definition says 形容詞 (い-adjectives) attach to で; い-adjectives use て (大きくて), and the cited examples use て, not で. — “な形容詞や名詞に付く。い形容詞は「〜くて」となる。” Also add a な-adjective example, since the source examples do not show で.

## Medium (19 entry findings)

- `batch-002.json:と:12` (seq 1008490) — medium — Example 「「何だと」と彼は聞き返した。」 nests the target inside a quotation and ends with quotative と; the sentence-final retort と is not the final particle. — End the example on the target, e.g. 「何だと？」 or 「本当か、と？」.
- `batch-001.json:に:15` (seq 2028990) — medium — Definition says に attaches to noun/masu stem, but the honorific is お/ご + noun/masu stem + になる; the paraphrase drops the honorific, so the paraphrase does not explain the sense. — Fix the pattern description and paraphrase (“お見えになる” etc.).
- `batch-001.json:に:19` (seq 2028990) — medium — “話題の人への敬意” narrows source “subject”; に+は/も does not itself add respect; example 「先生にはもう話した」 is a plain statement. — “「は」「も」に続いて、敬意を払う人を主題として示す助詞” and a clearer example.
- `batch-001.json:に:17` (seq 2028990) — medium — Paraphrase is a function description, not a rewording of 「野菜に果物に肉を買った」; the example is slightly forced. — “野菜や果物、肉などを買った、と品を並べて言う場面。” and a smoother example.
- `batch-001.json:は:1–3` (seq 2069620) — medium — New examples 「は、そのとおりです」「は、本当に驚いた」「は、もう一度言ってください」 use bare は that reads as the particle; the interjection is usually はあ/はっ/は？. — Use はあ/はっ/は？ in the examples.
- `batch-001.json:が:7` (seq 2028930) — medium — 「早く春が来てほしい。」 marks the subject of 来る; the desire comes from ほしい, so the が sense is not isolated. — Use 「新しい自転車がほしい。」 or 「水が飲みたい。」
- `batch-001.json:が:10` (seq 2028930) — medium — 「あいつが、偉そうに言うな。」 is an odd vocative; the scorn particle is clearer in 「この野郎が！」. — Replace the example.
- `batch-001.json:で:3` (seq 2028980) — medium — Definition “手段や道具” does not cover the source example 「2対1の予想で」 (rate/basis); definition and example mismatch. — Add 基準/割合 or use a tool example.
- `batch-001.json:で:5` (seq 2654270) — medium — 「きれいで、使いにくい。」 is ambiguous, not clearly contrastive; the paraphrase adds のに. — Use a clear contrast, e.g. 「この部屋は広くて、暗い。」
- `batch-001.json:で:1` (seq 2844355) — medium — Archaic sense (pos `arch`) has no register note; the note only says “打ち消しの形”. — Change that note to 「動詞の打ち消しの形に付く。古い言い方。」
- `batch-001.json:て:9` (seq 2086960) — medium — Paraphrase 「スペイン料理で、パエリアのほかに…」 is unnatural; で is wrong here. — “スペイン料理について、パエリアのほかに何があるか尋ねている。”
- `batch-002.json:と:1` (seq 1008490) — medium — Paraphrase 「長く歩くほど」 changes conditional と to proportional ほど. — “長く歩くと、かかとにたこができる。”
- `batch-002.json:と:9` (seq 1008490) — medium — “前の動作が終わった直後” is too narrow; source covers simultaneity/impetus (“見るとすぐ”). — “前の動作をきっかけに、すぐ次の動作が起きることを表す。”
- `batch-002.json:と:14` (seq 1008490) — medium — “自分に確認させる” is causative/unnatural; should be “自分で確認する”. — Fix the wording.
- `batch-002.json:な:4` (seq 2029110) — medium — Definition narrows source “now/well/I tell you/you know” (confirmation/emphasis) to “願いや気持ち”. — “文の終わりに付けて、気持ちを強めたり、軽く念を押したりする助詞。”
- `batch-002.json:な:6` (seq 2029110) — medium — Example 「いい湯だなあ」 expresses admiration, not seeking agreement; the paraphrase says 満足して言う, reinforcing the wrong sense. — Use a clear agreement example, e.g. 「今日は寒いな。」, and paraphrase “相手もそう思うか確認する場面。”
- `batch-002.json:ない:1` (seq 2861097) — medium — “程度を強める” is inaccurate for せわしない/だらしない; the suffix forms a state adjective, not simply an intensifier. — “形容詞の語幹に付いて、そのような状態だという意味の形容詞を作る接尾語。”
- `batch-002.json:も:3` (seq 2028940) — medium — “多さを強調” covers only large quantities; も also emphasizes small quantities in negatives (5分もかからない). — Broaden to “数量を強調する” and mention both.
- `batch-002.json:か:4` (seq 2028970) — medium — Paraphrase 「台所で何かが焦げるにおいがしないか、気づいただろうか。」 changes 焦げている to 焦げる and adds 気づいただろうか; not faithful. — “台所で何かが焦げているにおいがしないか、尋ねている。”

## Low (12 findings)

- `batch-001.json:の:1` — low — Paraphrase changes “visit my webpage” to “look at my page”. — “私のページに来て、私についてもっと知ってください。”
- `batch-001.json:の:5` — low — Paraphrase adds “不満を言う”, which the source does not state. — “父は夜、私を一人で外に出してくれない、と感情を込めて言う場面。”
- `batch-001.json:に:5` — low — “私あてにプレゼント” is unnatural; あて is for mail. — “私にプレゼントが送られてきた。”
- `batch-001.json:に:7` — low — “ある観点から見た場合を示す” is wordy. — “ある観点からの見方を示す。”
- `batch-001.json:は:1` (seq 2028920) — low — Paraphrase repeats the source sentence plus “という内容”; no rewording. — “あの犬について、しっぽが短いと述べている。”
- `batch-001.json:は:3` (seq 2028920) — low — Paraphrase repeats the source and loses the second は emphasis. — “母は決して早起きをしない、と強く言う。”
- `batch-001.json:を:4` (seq 2029010) — low — Paraphrase changes を過ぎる to になると, losing the time を. — “6時を過ぎると、社員は帰り始めた。”
- `batch-001.json:で:4` (seq 2028980) — low — “それから電話したらしい” shifts “so” to “after that”. — “だから電話したらしいが、相手が問題だった。”
- `batch-001.json:で:4` (seq 2654270) — low — Paraphrase adds “バスを使わず”, not in the source. — Remove the added fact.
- `batch-001.json:で:8` (seq 2654270) — low — Paraphrases use てほしい, a different request form from て alone. — “電話番号を教えて、と頼む場面。” / “窓を閉めて、と頼む場面。”
- `batch-002.json:か:3` (seq 2028970) — low — “お茶とコーヒーのどちらかはいかがか” is awkward. — “お茶かコーヒーでもどうかと勧める場面。”
- `batch-002.json:か:13` (seq 2028970) — low — Paraphrase adds “守ってあげたくなる” (opinion). — “彼女は弱くて、今にも倒れそうだ。”

## Count

- High: 11 (2 file-level provenance + 9 entry findings)
- Medium: 19
- Low: 12
- Entry-level high/medium total: 28
- Overall high/medium total: 30

No English, HTML, or markdown was found in the generated strings. Sense counts, note/info/xref counts, and definition/paraphrase lengths match the contract. The problems above are meaning, example, and register problems, not formatting.

## Five worst entries

1. **と (seq 1008490)** — 20 senses; two high/medium sentence-final senses have wrong examples (と:12, と:13), plus と:1, と:9, と:14.
2. **に (seq 2028990)** — 25 senses; ungrammatical causal example (に:25), incomplete honorific pattern (に:15), misleading respect definition (に:19), non-paraphrase (に:17).
3. **が (seq 2028930)** — the “and” example contains no conjunctive が (が:4); desire and scorn examples are weak (が:7, が:10).
4. **で (seq 2654270)** — the い-adjective + で rule is wrong (で:1); the contrast example is ambiguous (で:5).
5. **だ (seq 2654250)** — both examples fail their senses: copula for the past auxiliary (だ:1), nonstandard dialect for the mild imperative (だ:2).

Runners-up: **が (seq 2872273)** — wrong dialect region (Tosa labelled Kyushu), and **ない (seq 2257550)** — ない described as attaching to the dictionary form.
