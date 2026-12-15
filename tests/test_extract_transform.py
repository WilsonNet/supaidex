import copy

import pytest

from supaidex.extract import flat_senses, parse_entry
from supaidex.tags_ja import label_for, localize_def_tags, title_for
from supaidex.transform import apply_generated


def make_row(term="歩く", reading="あるく", english="to walk", example=True):
    sense_content = [
        {"tag": "ul", "data": {"content": "glossary"}, "content": {"tag": "li", "content": english}}
    ]
    if example:
        sense_content.append(
            {
                "tag": "div",
                "data": {"content": "extra-info"},
                "content": [
                    {
                        "tag": "div",
                        "data": {"class": "extra-box", "content": "example-sentence"},
                        "content": [
                            {
                                "tag": "div",
                                "data": {"content": "example-sentence-a"},
                                "content": {"tag": "span", "lang": "ja", "content": "駅まで歩く。"},
                            },
                            {
                                "tag": "div",
                                "data": {"content": "example-sentence-b"},
                                "content": {
                                    "tag": "span",
                                    "lang": "en",
                                    "content": "Walk to the station.",
                                },
                            },
                        ],
                    }
                ],
            }
        )
    return [
        term,
        reading,
        "★",
        "v5",
        200,
        [
            {
                "type": "structured-content",
                "content": [
                    {
                        "tag": "div",
                        "data": {"content": "sense-group"},
                        "content": [
                            {
                                "tag": "span",
                                "title": "Godan verb with 'ku' ending",
                                "data": {"class": "tag", "code": "v5k", "content": "part-of-speech-info"},
                                "content": "5-dan",
                            },
                            {"tag": "div", "data": {"content": "sense"}, "content": sense_content},
                        ],
                    },
                    {
                        "tag": "div",
                        "data": {"content": "attribution"},
                        "content": {"tag": "a", "href": "https://example.invalid", "content": "JMdict"},
                    },
                ],
            }
        ],
        1514320,
        "",
    ]


def test_parse_entry():
    model = parse_entry(make_row())
    assert model["term"] == "歩く"
    assert model["groups"][0]["pos"] == ["v5k"]
    senses = flat_senses(model)
    assert len(senses) == 1
    assert senses[0]["defs"] == ["to walk"]
    assert senses[0]["examples"] == [{"ja": "駅まで歩く。", "en": "Walk to the station."}]
    assert senses[0]["notes"] == []
    assert senses[0]["xrefs"] == []


def test_apply_generated_keeps_structure():
    row = make_row()
    generated = {
        "senses": [
            {
                "defs": ["足を交互に動かして、地面を進む。"],
                "notes": [],
                "example_ja": None,
                "example_paraphrases": ["駅まで歩いて行く。"],
                "info": [],
                "xrefs": [],
                "antonyms": [],
            }
        ]
    }
    glossary, def_tags = apply_generated(row, generated)
    assert def_tags == "★"
    assert glossary[0]["type"] == "structured-content"
    body = glossary[0]["content"][0]["content"]
    assert body[0]["content"] == "五段動詞（く型）"
    sense = body[1]["content"]
    assert sense[0]["content"][0]["content"] == "足を交互に動かして、地面を進む。"
    example_b = sense[1]["content"][0]["content"][1]["content"]
    assert example_b["lang"] == "ja"
    assert example_b["content"] == "言い換え：駅まで歩いて行く。"


def test_apply_generated_rejects_sense_mismatch():
    row = make_row()
    with pytest.raises(ValueError):
        apply_generated(row, {"senses": []})


def test_apply_generated_adds_example_when_source_has_none():
    row = make_row(example=False)
    generated = {
        "senses": [
            {
                "defs": ["足を動かして進む。"],
                "notes": [],
                "example_ja": "毎朝、駅まで歩く。",
                "example_paraphrases": ["毎朝、駅まで歩いて行く。"],
                "info": [],
                "xrefs": [],
                "antonyms": [],
            }
        ]
    }
    glossary, _ = apply_generated(row, generated)
    body = glossary[0]["content"][0]["content"]
    sense = body[1]["content"]
    boxes = sense[1]["content"]
    assert boxes[0]["content"]["data"]["content"] == "example-sentence"
    assert boxes[0]["content"]["content"][0]["content"]["content"] == "毎朝、駅まで歩く。"


def test_localize_def_tags_keeps_nbsp_names_together():
    assert localize_def_tags("★ priority\u00a0form") == "★ 優先表記"
    assert localize_def_tags("rarely\u00a0used\u00a0form") == "まれな表記"


def test_tag_labels():
    assert label_for("n") == "名詞"
    assert title_for("v5k") == "くで終わる五段動詞"
    assert label_for("unknown-code") == "unknown-code"
