from chokepoint.quotes import normalize, quote_problem

FILING = normalize("""Demand for our vessels depends on
oil\u00a0prices. The Company\u2019s vessels trade \u2014 mostly \u2014 through the Strait of Hormuz, and any closure
could harm results.""")


def test_match_ignores_line_breaks_and_typography():
    assert quote_problem("The Company's vessels trade - mostly - through the Strait of Hormuz", FILING) is None


def test_one_changed_word_is_rejected():
    assert quote_problem("The Company's vessels trade - rarely - through the Strait of Hormuz", FILING) == "not found in the filing text"


def test_changed_case_is_rejected():
    assert quote_problem("the company's vessels trade - mostly - through the Strait of Hormuz", FILING) is not None


def test_stitched_quote_is_rejected():
    assert "ellipsis" in quote_problem("Demand for our vessels depends on oil prices... could harm results.", FILING)


def test_short_fragment_is_rejected():
    assert quote_problem("Strait of Hormuz", FILING) == "too short to be evidence"
