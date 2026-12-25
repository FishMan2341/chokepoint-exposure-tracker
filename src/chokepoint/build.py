"""Rebuild every dataset: python -m chokepoint.build

Downloads are cached in data/raw/, so a second run works offline.
  --refresh-transits   download the latest PortWatch data again
  --rescan-companies   redo the 50-minute scan of SEC company metadata; it resumes if interrupted, so
                       delete data/raw/submissions_extract.jsonl first to start from scratch
"""
import argparse

import pandas as pd

from . import scoring, transits, universe
from .config import DISRUPTION_START, EVENT_NAME, FILING_CUTOFF, PROCESSED, RAW, REFERENCE
from .passages import TERMS, find
from .quotes import normalize


def load_evidence() -> pd.DataFrame:
    return pd.read_csv(REFERENCE / "evidence_coding.csv", keep_default_na=False, dtype={"points": int})


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--refresh-transits", action="store_true")
    parser.add_argument("--rescan-companies", action="store_true")
    args = parser.parse_args()
    PROCESSED.mkdir(parents=True, exist_ok=True)

    daily, spells = transits.build(refresh=args.refresh_transits)
    print(f"transits: {len(daily):,} rows to {daily['date'].max():%Y-%m-%d}, {len(spells)} disruptions")

    if args.rescan_companies:
        universe.scan()
    companies, passed_over = universe.select(pd.read_csv(universe.CANDIDATES, dtype={"accession": str}))
    assert (companies["filing_date"] <= FILING_CUTOFF.isoformat()).all()
    texts = {row.ticker: (RAW / "filings" / f"{row.text_key}.txt").read_text(encoding="utf-8")
             for row in companies.itertuples()}
    companies.drop(columns="text_key").to_csv(PROCESSED / "companies.csv", index=False)
    passed_over.to_csv(PROCESSED / "companies_passed_over.csv", index=False)
    print(f"companies: {len(companies)} chosen, {len(passed_over)} passed over")

    hits = []
    for ticker, text in texts.items():
        found = find(text)
        hits.append({"ticker": ticker, **{f"{c} {q}": len(found[c, q]) for c, q in TERMS}})
    pd.DataFrame(hits).to_csv(PROCESSED / "term_hits.csv", index=False)

    evidence = load_evidence()
    scoring.check_evidence(evidence, {t: normalize(text) for t, text in texts.items()})
    source = companies[["ticker", "filing_date", "accession", "filing_url", "archive_url"]]
    evidence.merge(source, on="ticker", validate="many_to_one").to_csv(PROCESSED / "evidence.csv", index=False)
    print(f"evidence: {len(evidence)} quotes, all found word for word in their filings")

    scores = scoring.score_all(companies, evidence)
    scores.to_csv(PROCESSED / "scores.csv", index=False)
    second = pd.read_csv(REFERENCE / "second_coder.csv", keep_default_na=False)
    pd.DataFrame([
        {"ticker": r.ticker, **scoring.combine(r.route, r.footprint, r.price, r.side)} for r in second.itertuples()
    ]).to_csv(PROCESSED / "scores_second_coder.csv", index=False)
    print(f"scores for {EVENT_NAME} (start {DISRUPTION_START}): {scores['direction'].value_counts().to_dict()}")


if __name__ == "__main__":
    main()
