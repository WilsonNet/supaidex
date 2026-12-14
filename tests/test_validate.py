import json
import zipfile
from pathlib import Path

from agentdex.build import _dump, _tag_bank
from agentdex.tags_ja import label_for
from agentdex.validate import validate


def make_glossary(defs, paraphrase="駅まで歩いて行く。", example=True):
    sense_content = [
        {"tag": "ul", "data": {"content": "glossary"}, "content": [{"tag": "li", "content": line} for line in defs]}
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
                                    "lang": "ja",
                                    "content": "言い換え：" + paraphrase,
                                },
                            },
                        ],
                    }
                ],
            }
        )
    return [
        {
            "type": "structured-content",
            "content": [
                {
                    "tag": "div",
                    "data": {"content": "sense-group"},
                    "content": [
                        {
                            "tag": "span",
                            "data": {"class": "tag", "code": "v5k", "content": "part-of-speech-info"},
                            "content": label_for("v5k"),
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
    ]


def write_zip(path: Path, glossary):
    index = {
        "title": "AgentDex",
        "format": 3,
        "revision": "2026.12.14.1",
        "sequenced": True,
        "sourceLanguage": "ja",
        "targetLanguage": "ja",
    }
    row = ["歩く", "あるく", "★", "v5", 200, glossary, 1514320, ""]
    with zipfile.ZipFile(path, "w") as zip_file:
        zip_file.writestr("index.json", json.dumps(index, ensure_ascii=False))
        zip_file.writestr("styles.css", "span {}")
        zip_file.writestr("tag_bank_1.json", _dump(_tag_bank()))
        zip_file.writestr("term_bank_1.json", _dump([row]))


def test_valid_zip(tmp_path):
    path = tmp_path / "agentdex.zip"
    write_zip(path, make_glossary(["足を交互に動かして、地面を進む。"]))
    report = validate(path, check_source=False)
    assert report.errors == []


def test_circular_definition_is_reported(tmp_path):
    path = tmp_path / "agentdex.zip"
    write_zip(path, make_glossary(["歩くこと。"]))
    report = validate(path, check_source=False)
    assert any("circular" in error for error in report.errors)


def test_leftover_english_is_reported(tmp_path):
    path = tmp_path / "agentdex.zip"
    write_zip(path, make_glossary(["walking around"]))
    report = validate(path, check_source=False)
    assert any("leftover Latin" in error for error in report.errors)


def test_missing_example_is_reported(tmp_path):
    path = tmp_path / "agentdex.zip"
    write_zip(path, make_glossary(["足を交互に動かして、地面を進む。"], example=False))
    report = validate(path, check_source=False)
    assert any("no example" in error for error in report.errors)
