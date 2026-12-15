# AgentDex QA report

- scope: seed (3,000 sequences)
- entries: 3000
- senses: 7268
- definition lines: 9004
- paraphrases: 7649
- new examples: 3535
- flags: 22

## Flags by code

| code | count | severity |
| --- | ---: | --- |
| `new_example_missing_headword` | 14 | medium |
| `paraphrase_is_source_sentence` | 8 | high |

## Entries by primary part of speech

| bucket | entries |
| --- | ---: |
| nouns | 1393 |
| verbs | 1016 |
| adjectives | 387 |
| adverbs | 99 |
| function | 54 |
| other | 30 |
| expressions | 21 |

## Repeated definitions across entries

A repeated line is not automatically wrong, but a line shared by many unrelated
entries is usually generic filler. Check its owners before fixing.

| line | entries | occurrences |
| --- | ---: | ---: |
| 古い言い方。 | 14 | 14 |
| 中国語の読みとして使う。 | 10 | 10 |
| また、その内容。 | 3 | 3 |
| 数字の後ろに付けて使う。 | 3 | 3 |
| 物の外側の、平らな部分。 | 3 | 3 |
| 話し手の近くにある物を指す言葉。 | 3 | 3 |
| 「1、2」のように数を付けて使う。 | 2 | 2 |
| ある物事を初めて始めた人。 | 2 | 2 |
| せかせかして、じっとしていられない。 | 2 | 2 |
| その場の雰囲気。 | 2 | 2 |
| その県にある市の名前。 | 2 | 2 |
| また、その役の人。 | 2 | 2 |
| ヨーロッパの中央にある国。 | 2 | 2 |
| 中国の天文学で、二十八宿の一つ。 | 2 | 2 |
| 二つ以上の物事の間に差がある。 | 2 | 2 |
| 人が住むための建物。 | 2 | 2 |
| 人が生まれてから死ぬまでの時間。 | 2 | 2 |
| 体が大きく、立派な男性。 | 2 | 2 |
| 何かをするのに、ちょうどよい時。 | 2 | 2 |
| 値段を安くすること。 | 2 | 2 |

## Homograph clusters (same term and reading, different sequence)

Legitimate homographs exist, but clusters need a sense-order and register check.

| term | reading | sequences |
| --- | --- | --- |
| バス | バス | 1098390, 2845312, 2845314, 2845315 |
| パン | パン | 1103090, 2827858, 2850596, 2850597 |
| あれ | あれ | 1000580, 2847612, 2859257 |
| で | で | 2028980, 2654270, 2844355 |
| タイ | タイ | 1075830, 1411550, 2005380 |
| あの | あの | 1000420, 1000430 |
| が | が | 2028930, 2872273 |
| これ | これ | 1628530, 2216120 |
| そう | そう | 1006610, 2137720 |
| それ | それ | 1006970, 2216210 |
| だ | だ | 2089020, 2654250 |
| と | と | 1008490, 2872968 |
| どう | どう | 1008910, 2255350 |
| ない | ない | 2257550, 2861097 |
| ね | ね | 2029080, 2841117 |
| は | は | 2028920, 2069620 |
| よる | よる | 1168660, 2818630 |
| カラー | カラー | 1038500, 2853151 |
| ガン | ガン | 1040560, 1217110 |
| キャリア | キャリア | 1041980, 2851543 |

## Flag details

### `new_example_missing_headword` (14)

- する#1157170:8 — 彼は落ち着いた顔をしている。
- する#1157170:11 — 彼を班長にした。
- する#1157170:12 — 古い家を店にした。
- する#1157170:13 — 箱を机にしている。
- する#1157170:14 — 自分のことを不幸にしている。
- する#1157170:17 — 出かけようとした。
- 受ける#1329590:7 — その話にはウケる。
- よる#1168660:4 — その会社は大阪に拠る。
- 主#1324940:2 — 狂言のオモを演じる。
- 道#2268290:2 — あづまぢは遠かった。
- 上がる#1352290:26 — 京都では住所に上ルを付ける。
- 決まる#1591420:7 — キマった顔をしている。
- うち#2859852:1 — ボールを打ち返す。
- 帽子#1519170:2 — ボウシで相手の石の逃げ道をふさぐ。

### `paraphrase_is_source_sentence` (8)

- 前#1392580:8 — 上着の前が合わなかったという話。
- 日#1463770:4 — 会議の日を決めなさい。
- 毛#1533820:1 — 飼い猫の毛のつやが悪くなった。
- から#1002980:4 — 水は酸素と水素からできている。
- から#1002980:4 — 紙は木から作られる。
- から#1002980:16 — やるからには、最善を尽くしなさい。
- 七#1319210:1 — 私は今朝、7時に起きた、という意味。
- で#2654270:4 — 彼は歩いて学校へ行く。

## Review bucket × code matrix

| bucket | new_example_missing_headword | paraphrase_is_source_sentence |
| --- | ---: | ---: |
| nouns | 1 | 3 |
| verbs | 11 |  |
| adjectives | 1 | 1 |
| adverbs |  |  |
| function |  | 4 |
| other | 1 |  |
| expressions |  |  |

## How to use this report

1. Fix `error` and `high` findings by editing the source generated JSON, not
   `definitions.json` or the zip. Find the sequence in `data/generated/*.json`.
2. Re-run `python -m agentdex.merge && python -m agentdex.build && python -m agentdex.validate dist/agentdex.zip`.
3. Use `tools/review_pack.py` to sample entries for semantic review; this report
   cannot judge whether a definition is correct or natural.
4. Record the review in `data/reviews/`, update `data/reviews/COVERAGE.md`, and
   update `docs/qa.md`.
