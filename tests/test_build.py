from supaidex.build import _rules_for


def row(rules=""):
    return ["歩く", "あるく", "★", rules, 200, [], 1514320, ""]


def test_godan_rule_gets_both_consumers():
    model = {"groups": [{"pos": ["v5k", "vi"]}]}
    assert _rules_for(row("v5"), model) == "v5 v5k"


def test_ichidan_rule_stays_generic():
    model = {"groups": [{"pos": ["v1"]}]}
    assert _rules_for(row("v1"), model) == "v1"


def test_suru_rule_gets_detailed_tag():
    model = {"groups": [{"pos": ["vs-i"]}]}
    assert _rules_for(row("vs"), model) == "vs vs-i"


def test_noun_has_no_rules():
    model = {"groups": [{"pos": ["n"]}]}
    assert _rules_for(row(""), model) == ""


def test_fallback_keeps_known_rule_when_pos_is_missing():
    assert _rules_for(row("adj-i"), {"groups": []}) == "adj-i"
