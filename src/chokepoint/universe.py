"""Company universe: a mechanical rule applied to SEC metadata, with no hand-picked names.

scan()    slow, network: every large 10-K filer's SIC code and last 10-K before the event.
select()  applies the group rule to the frozen scan, reading each filing's cover page for its listing.
"""
import json
from datetime import date, timedelta

import pandas as pd

from .config import (
    COMPANIES_PER_GROUP, CRUISE_CIKS, FILING_CUTOFF, GROUPS, KEEP_ALL, MAX_FILING_AGE_DAYS,
    MIN_REVENUE, RAW, REFERENCE, REVENUE_YEAR, SUBSIDIARY_CIKS,
)
from .filings import cached_html, cover_listing, load_text, sec_url
from .http import NotFound, get

REVENUE_TAGS = [
    "Revenues",
    "RevenueFromContractWithCustomerExcludingAssessedTax",
    "RevenueFromContractWithCustomerIncludingAssessedTax",
    "RegulatedAndUnregulatedOperatingRevenue",
]
CANDIDATES = REFERENCE / "company_candidates.csv"


def revenue_by_cik() -> dict[int, float]:
    """Largest annual revenue figure each filer tagged for the reference year."""
    revenue: dict[int, float] = {}
    for tag in REVENUE_TAGS:
        url = f"https://data.sec.gov/api/xbrl/frames/us-gaap/{tag}/USD/CY{REVENUE_YEAR}.json"
        for row in get(url).json()["data"]:
            revenue[row["cik"]] = max(revenue.get(row["cik"], 0), row["val"])
    return revenue


def last_10k_before(recent: dict, cutoff: date) -> dict | None:
    """Latest original 10-K filed on or before the cutoff. 10-K/A and 20-F are ignored on purpose."""
    rows = [
        {
            "accession": recent["accessionNumber"][i],
            "filing_date": recent["filingDate"][i],
            "report_date": recent["reportDate"][i],
            "document": recent["primaryDocument"][i],
        }
        for i, form in enumerate(recent["form"])
        if form == "10-K" and recent["filingDate"][i] <= cutoff.isoformat()
    ]
    return max(rows, key=lambda r: r["filing_date"]) if rows else None


def scan() -> pd.DataFrame:
    revenue = {c: v for c, v in revenue_by_cik().items() if v >= MIN_REVENUE}
    cache = RAW / "submissions_extract.jsonl"
    cache.parent.mkdir(parents=True, exist_ok=True)
    done = {}
    if cache.exists():
        done = {r["cik"]: r for r in map(json.loads, cache.read_text(encoding="utf-8").splitlines())}
    with cache.open("a", encoding="utf-8") as out:
        for cik in sorted(revenue, key=revenue.get, reverse=True):
            if cik in done:
                continue
            sub = get(f"https://data.sec.gov/submissions/CIK{cik:010d}.json", gap=0.2).json()
            row = {
                "cik": cik,
                "company": sub["name"],
                "ticker": (sub["tickers"] or [""])[0],
                "exchange": (sub["exchanges"] or [""])[0] or "",
                "sic": sub["sic"],
                "sic_description": sub["sicDescription"],
                **(last_10k_before(sub["filings"]["recent"], FILING_CUTOFF) or {}),
            }
            out.write(json.dumps(row) + "\n")
            out.flush()
            done[cik] = row
    frame = pd.DataFrame([done[c] for c in revenue])
    frame["revenue_usd"] = frame["cik"].map(revenue)
    frame = frame.sort_values("revenue_usd", ascending=False)
    REFERENCE.mkdir(parents=True, exist_ok=True)
    frame.to_csv(CANDIDATES, index=False)
    return frame


def eligible(candidates: pd.DataFrame) -> pd.DataFrame:
    """Candidates in one of our groups with a recent enough pre-event 10-K, largest first."""
    group_of = {sic: group for group, sics in GROUPS.items() for sic in sics}
    frame = candidates.assign(group=pd.to_numeric(candidates["sic"], errors="coerce").map(group_of))
    oldest = (FILING_CUTOFF - timedelta(days=MAX_FILING_AGE_DAYS)).isoformat()
    dated = frame["filing_date"].fillna("").between(oldest, FILING_CUTOFF.isoformat())
    excluded = frame["cik"].isin(CRUISE_CIKS | SUBSIDIARY_CIKS)
    return frame[frame["group"].notna() & dated & ~excluded].sort_values("revenue_usd", ascending=False)


def select(candidates: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Walk down each group by revenue and keep the first companies listed on NYSE or Nasdaq.

    Returns (chosen, passed_over). Every company skipped on the way down is reported with a reason.
    """
    pool = eligible(candidates)
    chosen, passed_over = [], []
    for group in GROUPS:
        kept = 0
        for row in pool[pool["group"] == group].to_dict("records"):
            if kept == COMPANIES_PER_GROUP and group not in KEEP_ALL:
                break
            url = sec_url(row["cik"], row["accession"], row["document"])
            key = f"{row['cik']}_{row['accession']}"
            skipped = {"company": row["company"], "group": group, "filing_url": url}
            try:
                _, archive_url = load_text(key, url, row["filing_date"])
            except NotFound:
                passed_over.append({**skipped, "reason": "filing text not in the Internet Archive"})
                continue
            symbol, exchange = cover_listing(cached_html(key), row["ticker"] if isinstance(row["ticker"], str) else "")
            if not symbol or not exchange:
                passed_over.append({**skipped, "reason": "no NYSE or Nasdaq listing on the filing's cover"})
                continue
            kept += 1
            chosen.append({
                "ticker": symbol, "company": row["company"], "group": group, "sic": int(row["sic"]),
                "cik": row["cik"], "exchange_on_cover": exchange, "revenue_fy2024_usd": int(row["revenue_usd"]),
                "filing_date": row["filing_date"], "fiscal_year_end": row["report_date"],
                "accession": row["accession"], "filing_url": url, "archive_url": archive_url, "text_key": key,
            })
    return pd.DataFrame(chosen), pd.DataFrame(passed_over, columns=["company", "group", "filing_url", "reason"])


if __name__ == "__main__":
    print(len(scan()))
