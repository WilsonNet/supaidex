# Review — basic vocabulary, generated batches 003 and 004

Reviewer: subagent (AI review), 2026-12-14.  
Files: `data/generated/batch-003.json` (16 entries, 91 senses) and
`data/generated/batch-004.json` (24 entries, 79 senses).  
Source checked: Jitendex `[2026-11-23]` sense data.

**Scope note.** The current `data/batches/batch-003.json` (42 entries: 作品, 使用, 間, …)
and `data/batches/batch-004.json` (29 entries: 知る, 多く, 代表, …) do not contain the terms
in these generated files. The generated files do not correspond to the current batching: they
contain 40 entries (16 + 24), while the current batch-003/004 contain 71 (42 + 29). Every
sequence was matched against its actual source entry across `data/batches/*.json`, and the review
below uses that entry. Merge is sequence-based, so the stale batch names do not block a merge,
but do not regenerate by the current batch names and expect the same words.

## batch-003

- batch-003:から:16 — high — defs, note, xrefs and paraphrases all describe 「〜以上は」, a different grammar pattern; this から entry is 「〜からには／〜からは」. — Rewrite as 「「〜からには」の形で、前の事情を踏まえ、後の行動が当然だと表す。」; notes and xrefs must say からには, not 以上は.
- batch-003:から:18 — high — 「それをするだけで十分だ」 does not mean 見るからに ("just by looking, obviously"); it says "doing it is enough". — 「見ただけで、すぐそれと分かる様子を表す。「見るからに」のように使う。」
- batch-003:てる(でる):1–2 — high — term is 「てる」 but the source term is 「でる」 (てる is a variant); merge copies `entry.term`, so the headword becomes the variant and the でる entry is lost. — Set `term` to でる.
- batch-003:人(にん):1 — high — 「仲間の数」 is wrong; 人 counts people in general, not companions. — 「人の数を数える言葉。「3人」「10人」のように、数字の後ろに付く。」
- batch-003:から:14 — medium — def quotes 「子供にして」, but this から entry takes 「子供からして」; the note 「〜して」 is also missing から. — Use 「子供からして」 and 「〜からして／〜からが」.
- batch-003:から:1 — medium — 「「9時まで」と組み合わせて」 quotes only the end point; から pairs with まで, and the line repeats line 1. — 「「9時から5時まで」のように、「まで」と組で範囲を表す。」
- batch-003:から:10 — medium — line 1 says 以上, line 2 says 超える; からある means "at least that much", including equality, so 超える is too narrow and contradicts 以上. — 「少なくともその量はあることを表す。」
- batch-003:から:7 — medium — 「動作の持ち主」「誰がする側か」 is vague and misleading for the passive-source use (警官は犯人から銃を…); から marks the source/agent, not an owner. — 「動作をする人や、連絡をくれる相手を示す助詞。「先生からほめられた」のように使う。」
- batch-003:から:15 — medium — def uses 「〜と言っても」 but the entry's forms are 「〜といって／〜って」 (the note says so); と言っても is a different concessive. — 「「〜といって」の形で、その理由があっても後の内容は成り立たないと表す。」
- batch-003:から:19 — medium — new example 「昔の人は矢から鳥を射た。」 is stilted and reads as "from an arrow"; the archaic "by means of" use needs a verified pattern. — Replace with an attested example or drop the new example for this sense.
- batch-003:です:1 — medium — def limits です to 名詞・形容動詞, but い-adjectives also take です; the source example 「よろしいですか」 contains no です, so it cannot illustrate the copula. — 「名詞・形容詞・形容動詞に付く、丁寧な断定。」 and flag the example to the source editor.
- batch-003:ます:2 — medium — line 1 says respect to the affected person, line 2 says respect to the superior's action; ます is politeness, not 尊敬語, and the two lines contradict. — 「聞き手への丁寧さを添える。動作をする人・受ける人への敬意は別の敬語で表す。」
- batch-003:人(じん):2 — medium — 「専門家」 is too narrow for the -er suffix; 芸能人 is an entertainer, not an expert, and the example contradicts the def. — 「仕事や分野を表す言葉に付き、その仕事をする人を表す接尾辞。」
- batch-003:人(じん):3 — medium — example 「あの人は親切だ」 uses the standalone noun ひと, not the suffix じん in a compound; it does not illustrate this sense. — Use a compound example such as 「村人は親切だ。」
- batch-003:人(ひと):1 — medium — 「そこにいる、一人の者」 is over-narrow (people need not be physically there) and starts with 一人, which contains the headword. — 「一人の者。特定の誰かを指すときにも使う。」
- batch-003:ね(2841117):2 — medium — source example 「ねぇ、お願い。」 is the interjection ねえ, not the negative suffix ねえ; the paraphrase correctly describes the wrong sense. — Replace with a negative example (「今日は行かねえ。」) or add a note that this example is the interjection.
- batch-003:から:1 — low — paraphrases 2 and 4 drop から (「4月に始まる」「8時10分に始まる」), so the examples no longer show "from". — Keep 4月から/8時10分から.
- batch-003:から:4 — low — paraphrase replaces the target から with で (「水素でできている」); the example no longer shows this sense. — Keep から, or add a note that で is the paraphrase.
- batch-003:さ:1 — low — paraphrase only glosses 物憂さ as ゆううつな気分 and drops the sigh/sentence; 物憂さ is also above N3. — Reword the whole sentence simply and gloss 物憂さ.
- batch-003:さ:7 — low — new example 「おいさ、こっちへ来い。」 is not standard; さ as a rough vocative is dialectal/archaic. — Use a safer example or mark the register.
- batch-003:よ:2 — low — 「恋人に戻ってきてほしい」 reads as "come back to being my lover"; 我に帰れ means "come to your senses" (the source English "come back to me" is loose too). — 「恋人よ、正気に戻れ」のように。
- batch-003:する:6 — low — 「それにしましょう」 paraphrased as 「それをお願いします」; the point is choosing, not requesting. — 「それに決めた、という意味。」
- batch-003:する:17 — low — 「出かけようとした」 paraphrased as 「準備した」 (prepared), not "was about to/tried to". — 「出かけようとしていた、という意味。」
- batch-003:いる:2 — low — 「家に残る」 is less natural than 「家にいる」 for the stay-at-home sense. — 家にいる.
- batch-003:人(ひと):4 — low — paraphrase changes 君 (you) to その人 (that person): 「私はその人の味方だ」. — 私はあなたの味方だ.
- batch-003:こと:3 — low — 「お茶はいかがですこと。」 is stilted/rare; not a natural model. — Use a natural feminine polite example.
- batch-003:や:1 — low — second example 「僕は水泳が下手やねん」 is the Kansai copula や, not the listing particle; the paraphrase correctly labels it, but it does not illustrate sense 1. — Replace the example or note the homograph.
- batch-003:や:4 — low — 「…出来やしないや」 is sentence-final exclamation, not the haiku/renga 切れ sense. — Replace with a haiku-style example or note the different use.

## batch-004

- batch-004:日(んち):1 — high — example 「ごんちにまた来ます。」 is Hiroshima dialect for 五日, but the definition says only 話し言葉; learners outside Hiroshima will misuse it. — Add 「広島などの方言」 or replace with a non-dialect example.
- batch-004:日(ひ):1 — medium — 「明るくなってから、次に明るくなるまでの24時間」 defines a sunrise-to-sunrise cycle, overlaps sense 3 (daytime), and line 2 mixes in the counting unit; 日 as a calendar day is midnight-to-midnight. — 「1日。夜12時から次の夜12時までの24時間。」 and keep sense 3 separate.
- batch-004:日(ひ):4 — medium — paraphrase 「会議を行う時を決めなさい」 renders date as 時; the sense is 日 (date). — 「会議の日を決めなさい。」
- batch-004:日(か):1 — medium — new example 「三日後にまた会いましょう。」 uses 三日 as a duration (counter sense 2), not the day-of-month sense 1. — 「四月三日にまた会いましょう。」
- batch-004:そう(1006610):1 — medium — note says 「形容詞のます形の語幹」; adjectives have no ます form. — 「動詞のます形の語幹、または形容詞・形容動詞の語幹に付く。」
- batch-004:これ(1628530):5 — medium — def says "stresses the subject", but the example 「これは困ったぞ」 is an exclamation and the paraphrase says "surprised by something unexpected", contradicting the def. — Use a subject-stress example or redefine this sense as the idiom.
- batch-004:まで:4 — medium — the definition says "only/merely", but the example 「わざわざ行くまでもない」 illustrates までもない ("no need"), so def and example do not match. — Rewrite the definition to match the example: 「「〜するまでもない」の形で、そうする必要がない意を表す。」
- batch-004:たい:2 — medium — new example 「そなたはよくやった、たい。」 is stilted/invented; the archaic emphatic たい is not a safe model. — Use a documented example or add a register note.
- batch-004:なら:1 — medium — paraphrase 「感情に理性が曇らされたままだと」 is an unnatural passive; 理性が曇る is the natural collocation. — 「感情で理性が曇ったままだと、いつも見当違いのことをしてしまう。」
- batch-004:月(つき):3 — medium — 「夜、空の天体が反射して地上に届く光」 is vague and omits that sunlight is reflected by the moon; 天体 could be any object. — 「太陽の光が地球の周りを回る天体に当たり、反射して地上に届く光。」
- batch-004:中:8 — medium — new example 「中の等級の品を買う」 is unnatural; 中の等級 is not a normal collocation. — 「中程度の品を買う。」
- batch-004:月(つき):1 — low — 「夜に光って見える天体」 is over-narrow (visible by day) and says it shines rather than reflects; the paraphrase also replaces 月 with 天体. — 「地球の周りを回り、太陽の光を反射して明るく見える天体」; keep 月 in the paraphrase.
- batch-004:月(つき):3,4 — low — paraphrases replace 月 with 夜の明かり/天体, so the examples no longer show the headword. — 「窓から月の明かりが差し込む」「火星の周りを回る月は2つある」など.
- batch-004:まで:1 — low — includes 場所 in the time sense, overlapping sense 2 (to a place). — 「時間の終わりの点を示す助詞。」
- batch-004:なる:1 — low — 「ここなる場所」 is literary/tautological and the paraphrase 「ここにある場所」 is awkward; なる here is である, not にある. — Treat 「ここなる場所」 as 「この場所」; paraphrase 「この場所に集まれ」.
- batch-004:日(ひ):1 — low — paraphrase drops 日: 「寒い冬には向いていない」. — 「寒い冬の日には向いていない。」
- batch-004:その:1 — low — paraphrase changes その本屋 to あの本屋; その and あの have different deixis, and the example is meant to show その. — Keep 「その本屋」.
- batch-004:年(ねん):2 — low — 「4年の刑のところ、2年で釈放された」 is awkward; 刑期 is the word. — 「4年の刑期のうち2年で釈放された。」
- batch-004:中:1 — low — 「箱の内側に入れた」 is unnatural; 内側 is a surface, not the container interior. — 「箱の内部に入れた。」
- batch-004:中:9 — low — 「女性が客を取った店」 is a euphemism and 遊女 is a difficult historical word; the entry should be neutral and clear. — 「昔の遊郭。女性が客を取る店が並ぶ場所。」

## Summary

- High: **5**
- Medium: **22**
- Low: **21**
- Total findings: **48** across 170 senses.

Worst 5 entries:

1. **から** — two high-severity definition errors (s16 defines 以上は instead of からには; s18 misreads 見るからに), plus five medium pattern/register errors.
2. **人(にん)** — the counter is defined as counting 「仲間」, which is simply the wrong object.
3. **日(んち)** — a Hiroshima-dialect example (ごんち) is presented as general colloquial speech.
4. **月(つき)** — the Moon and moonlight definitions are vague, and paraphrases replace 月 with 天体/夜の明かり.
5. **てる(でる)** — the headword term is wrong (てる instead of でる), so the merged entry will be filed under the wrong term.

Close behind: **です** (definition too narrow, bad source example), **ます** (muddled respect explanation), **まで** (s4 example does not match the sense), **これ** (s5 definition/example mismatch).
