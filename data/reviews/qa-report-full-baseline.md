# Supaidex QA report

- scope: full port (211,900 sequences)
- entries: 211900
- senses: 246813
- definition lines: 258870
- paraphrases: 36090
- new examples: 3535
- flags: 693

## Flags by code

| code | count | severity |
| --- | ---: | --- |
| `paraphrase_is_source_sentence` | 655 | high |
| `new_example_missing_headword` | 30 | medium |
| `same_definition_twice_in_entry` | 6 | high |
| `ascii_punctuation` | 2 | low |

## Entries by primary part of speech

| bucket | entries |
| --- | ---: |
| nouns | 157803 |
| verbs | 27619 |
| adjectives | 15581 |
| expressions | 7235 |
| adverbs | 2589 |
| other | 600 |
| function | 473 |

## Repeated definitions across entries

A repeated line is not automatically wrong, but a line shared by many unrelated
entries is usually generic filler. Check its owners before fixing.

| line | entries | occurrences |
| --- | ---: | ---: |
| ワインの原料にするぶどうの品種の一つ。 | 54 | 54 |
| 夏に日本へ来る、ホトトギス科の渡り鳥。 | 28 | 28 |
| 旧約聖書に収められた書物の一つ。 | 27 | 27 |
| ロシア連邦内にある共和国。 | 19 | 19 |
| 古い言い方。 | 16 | 16 |
| 両生類の分類上のまとまりの一つ。 | 11 | 11 |
| 赤ワイン用のぶどう品種の一つ。 | 11 | 11 |
| 中国語の読みとして使う。 | 10 | 10 |
| 二十八宿の一つで、西方の七宿に属する。 | 10 | 10 |
| 旧暦の八月。 | 10 | 10 |
| 二十八宿の一つで、南方の七宿に属する。 | 9 | 9 |
| 山地に生えるカエデの一種の落葉樹。 | 9 | 9 |

## Homograph clusters (same term and reading, different sequence)

Legitimate homographs exist, but clusters need a sense-order and register check.

| term | reading | sequences |
| --- | --- | --- |
| モール | モール | 1134770, 2854294, 2854295, 2854296, 2854297 |
| アド | アド | 1016980, 2427500, 2860560, 2861909 |
| コロン | コロン | 1051760, 2864650, 2864651, 2868739 |
| サン | サン | 1058210, 2855208, 2855209, 2855210 |
| チン | チン | 1077380, 1078360, 2844792, 2844793 |
| バス | バス | 1098390, 2845312, 2845314, 2845315 |
| パン | パン | 1103090, 2827858, 2850596, 2850597 |
| パー | パー | 1100380, 2397590, 2842087, 2842088 |
| ライ | ライ | 1137740, 2850225, 2855122, 2855123 |
| ラック | ラック | 1139160, 2859585, 2859586, 2859587 |
| あれ | あれ | 1000580, 2847612, 2859257 |
| で | で | 2028980, 2654270, 2844355 |

## Flag details

### `paraphrase_is_source_sentence` (655)

- から#1002980:4 — 水は酸素と水素からできている。
- から#1002980:4 — 紙は木から作られる。
- から#1002980:16 — やるからには、最善を尽くしなさい。
- よこす#1013140:3 — 私が事務所にいる間は、電話をかけてよこさないでくれ。
- アルコール#1019280:1 — このビールはアルコール分が５％だ。
- アルファベット#1019530:1 — アルファベットを大文字で書きなさい。
- イエスマン#1021030:1 — 彼は何でも言うことを聞く、イエスマンも同然だった。
- シリウス#1063000:1 — シリウスを回る軌道は楕円形である。
- シンクロ#1063470:2 — 日本シンクロ界の悲願である金には、あと一歩で届かなかった。
- シンバル#1063770:1 — シンバルがジャーンと鳴った。
- スカート#1067470:1 — あなたのサロン風のスカートが好きです。
- スパイダー#1072020:1 — 私の好きな曲はハングリー・スパイダーです。
- ... and 643 more

### `new_example_missing_headword` (30)

- する#1157170:8 — 彼は落ち着いた顔をしている。
- する#1157170:11 — 彼を班長にした。
- する#1157170:12 — 古い家を店にした。
- する#1157170:13 — 箱を机にしている。
- する#1157170:14 — 自分のことを不幸にしている。
- する#1157170:17 — 出かけようとした。
- よる#1168660:4 — その会社は大阪に拠る。
- 開ける#1202450:4 — 古い部屋を空けて引っ越す。
- 開ける#1202450:6 — 東の空が明けてきた。
- 開ける#1202450:7 — 梅雨が明けて暑い夏が来た。
- 開ける#1202450:8 — 新しい年が明けた。
- 旗#1220240:2 — 寺の入り口に幡を立てる。
- ... and 18 more

### `same_definition_twice_in_entry` (6)

- 待ち人#1769860:2 — 人を待つ側の人。
- おお#2711110:2 — 出す声。
- おお#2711110:3 — 出す声。
- おお#2711110:4 — 出す声。
- 狭し#2729780:2 — 幅や奥行きが小さく、ゆとりがない。
- フレーム#2861840:2 — 炎。ほのお。

### `ascii_punctuation` (2)

- トップシーン#1085100:1 — 物語でいちばん大切な場面のこと.
- メタキャラクタ#2333510:1 — 通常の文字ではなく、特別な意味を持つ記号。正規表現の「.」など。

## Review bucket × code matrix

| bucket | paraphrase_is_source_sentence | new_example_missing_headword | same_definition_twice_in_entry | ascii_punctuation |
| --- | ---: | ---: | ---: | ---: |
| nouns | 384 | 8 | 2 | 2 |
| verbs | 152 | 19 |  |  |
| adjectives | 66 | 1 | 1 |  |
| expressions | 21 |  | 3 |  |
| adverbs | 25 |  |  |  |
| other | 1 | 1 |  |  |
| function | 6 | 1 |  |  |

## How to use this report

1. Inspect a sequence with `python tools/full_edit.py --show <seq>`; patch
   full-port findings with `python tools/full_edit.py --patch fixes.json`
   (or `tools/full_repair.py --fix` for variant/Latin repairs). Seed
   sequences also exist in `data/generated/*.json` and accept seed fixes.
2. Rebuild with `python tools/full_port.py build --date YYYY-MM-DD`, then re-run
   `python -m supaidex.validate dist/supaidex-full.zip --full`,
   `python tools/full_repair.py`, and `python tools/qa_report.py --full`.
3. Use `tools/review_pack.py --full` to sample entries for semantic review; this
   report cannot judge whether a definition is correct or natural.
4. Record the review in `data/reviews/`, update `data/reviews/COVERAGE.md`, and
   update `docs/qa.md`.
