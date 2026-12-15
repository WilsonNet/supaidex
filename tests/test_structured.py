from supaidex.structured import clean_text, query_of, text


def test_text_skips_ruby_reading():
    node = {
        "tag": "span",
        "content": [
            {"tag": "ruby", "content": ["学", {"tag": "rt", "content": "がっ"}]},
            {"tag": "ruby", "content": ["校", {"tag": "rt", "content": "こう"}]},
        ],
    }
    assert text(node) == "学校"


def test_text_handles_string_and_list_content():
    assert text("abc") == "abc"
    assert text(["a", {"tag": "span", "content": "b"}]) == "ab"


def test_clean_text_collapses_space():
    assert clean_text({"tag": "span", "content": " a  b \n c "}) == "a b c"


def test_query_of_extracts_query_parameter():
    node = {"tag": "a", "href": "?query=%E7%8C%AB&wildcards=off&primary_reading=%E3%81%AD%E3%81%93"}
    assert query_of(node) == "猫"
    assert query_of({"tag": "a"}) is None
