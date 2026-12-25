"""Checks on the committed files, so a hand edit or a stale build is caught."""
import pandas as pd
import pytest

from chokepoint.build import load_evidence
from chokepoint.config import FILING_CUTOFF, PROCESSED, RAW
from chokepoint.quotes import normalize
from chokepoint.scoring import check_evidence, score_all


@pytest.fixture(scope="module")
def companies():
    return pd.read_csv(PROCESSED / "companies.csv")


def test_every_filing_predates_the_event(companies):
    assert (companies["filing_date"] <= FILING_CUTOFF.isoformat()).all()
    assert companies["ticker"].is_unique


def test_committed_scores_match_the_committed_evidence(companies):
    committed = pd.read_csv(PROCESSED / "scores.csv", keep_default_na=False)
    pd.testing.assert_frame_equal(score_all(companies, load_evidence()), committed, check_dtype=False)


def test_every_quote_is_in_its_filing(companies):
    texts = {}
    for c in companies.itertuples():
        path = RAW / "filings" / f"{c.cik}_{c.accession}.txt"
        if not path.exists():
            pytest.skip("filings not downloaded; run python -m chokepoint.build first")
        texts[c.ticker] = normalize(path.read_text(encoding="utf-8"))
    check_evidence(load_evidence(), texts)
