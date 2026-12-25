from chokepoint.filings import cover_listing, html_to_text, sec_url
from chokepoint.passages import find
from chokepoint.universe import eligible, last_10k_before

import pandas as pd

from chokepoint.config import FILING_CUTOFF


def tag(name, value):
    return f'<ix:nonNumeric name="dei:{name}">{value}</ix:nonNumeric>'


def test_html_to_text_drops_hidden_data_and_keeps_words_apart():
    html = "<html><body><ix:header>hidden 123</ix:header><p>First&nbsp;line</p><div>Second <b>li</b>ne</div></body></html>"
    assert html_to_text(html) == "First line\nSecond line"


def test_cover_uses_any_major_exchange_not_just_the_first():
    html = tag("SecurityExchangeName", "CHX") + tag("TradingSymbol", "HAL") + tag("SecurityExchangeName", "New York Stock Exchange")
    assert cover_listing(html) == ("HAL", "New York Stock Exchange")


def test_cover_without_tags_needs_ticker_printed_beside_exchange():
    html = "<table><tr><td>Class A common stock</td><td>VG</td><td>New York Stock Exchange</td></tr></table>"
    assert cover_listing(html, "VG") == ("VG", "New York Stock Exchange")
    assert cover_listing(html, "ZZ") == ("", "")


def test_unlisted_company_is_not_eligible_for_listing():
    assert cover_listing("<p>There is no public market for these interests.</p>") == ("", "")


def test_last_10k_ignores_later_filings_amendments_and_20f():
    recent = {
        "form": ["10-K", "10-K/A", "20-F", "10-K", "10-K"],
        "filingDate": ["2026-03-02", "2026-02-20", "2026-02-19", "2026-02-10", "2025-02-10"],
        "accessionNumber": list("abcde"), "reportDate": [""] * 5, "primaryDocument": [""] * 5,
    }
    assert last_10k_before(recent, FILING_CUTOFF)["accession"] == "d"


def test_eligible_drops_stale_filings_cruise_lines_and_other_industries():
    rows = pd.DataFrame({
        "cik": [1, 2, 815097, 4], "sic": [4412, 4412, 4400, 9999], "revenue_usd": [1, 2, 3, 4],
        "filing_date": ["2026-02-01", "2024-02-01", "2026-02-01", "2026-02-01"],
    })
    assert eligible(rows)["cik"].tolist() == [1]


def test_sec_url_strips_accession_dashes():
    assert sec_url(34088, "0000034088-26-000045", "x.htm").endswith("/34088/000003408826000045/x.htm")


def test_search_terms_do_not_match_inside_other_words():
    hits = find("We own two Suezmax tankers. We use AI powered search tools. Ships avoid the Suez Canal.")
    assert hits["Suez / Red Sea", "route"] == ["Ships avoid the Suez Canal."]
