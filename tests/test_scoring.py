import pandas as pd
import pytest

from chokepoint.quotes import normalize
from chokepoint.scoring import check_evidence, direction, price_side, score_company


def row(question, points, side="", chokepoint="Hormuz"):
    return {"chokepoint": chokepoint, "question": question, "points": points, "side": side}


@pytest.mark.parametrize("footprint, side, expected", [
    (0, "sells", "helped"), (0, "buys", "hurt"), (2, "buys", "hurt"), (1, "", "hurt"),
    (1, "sells", "mixed"), (0, "both", "mixed"), (0, "", "unclear"),
])
def test_direction_rules(footprint, side, expected):
    assert direction(footprint, side) == expected


def test_stronger_side_wins_and_ties_are_both():
    assert price_side([row("price", 2, "sells"), row("price", 1, "buys")]) == "sells"
    assert price_side([row("price", 1, "sells"), row("price", 1, "buys")]) == "both"
    assert price_side([]) == ""


def test_magnitude_adds_questions_and_takes_the_highest_quote():
    score = score_company([row("route", 1), row("route", 2), row("price", 2, "sells")])
    assert (score["magnitude"], score["direction"], score["signed_score"]) == (4, "helped", 4)
    assert score["disclosure"] == "named"


def test_mixed_company_keeps_magnitude_but_signs_to_zero():
    score = score_company([row("footprint", 2), row("price", 2, "sells")])
    assert (score["magnitude"], score["direction"], score["signed_score"], score["net_score"]) == (4, "mixed", 0, 0)


def test_silence_is_labelled_not_treated_as_a_finding():
    score = score_company([])
    assert (score["disclosure"], score["direction"], score["magnitude"]) == ("silent", "unclear", 0)


def test_other_chokepoints_do_not_leak_into_the_hormuz_score():
    score = score_company([row("route", 2, chokepoint="Suez / Red Sea")])
    assert (score["magnitude"], score["suez_red_sea_route"]) == (0, 2)


def evidence(**changes):
    base = {"ticker": "AAA", "chokepoint": "Hormuz", "question": "price", "points": 1, "side": "buys",
            "quote": "Fuel is a significant operating expense for us."}
    return pd.DataFrame([{**base, **changes}])


TEXTS = {"AAA": normalize("Risk factors. Fuel is a significant operating expense for us. Other text.")}


def test_valid_evidence_passes():
    check_evidence(evidence(), TEXTS)


@pytest.mark.parametrize("changes, message", [
    ({"quote": "Fuel is a trivial operating expense for us."}, "not found"),
    ({"ticker": "BBB"}, "not in the universe"),
    ({"side": ""}, "side is required"),
    ({"points": 3}, "points must be"),
    ({"chokepoint": "Panama"}, "coded for Hormuz only"),
])
def test_bad_evidence_stops_the_build(changes, message):
    with pytest.raises(ValueError, match=message):
        check_evidence(evidence(**changes), TEXTS)
