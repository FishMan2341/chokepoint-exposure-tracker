"""Yahoo Finance daily prices and SEC earnings-release dates for the returns test.

Everything downloaded here is cached in data/prices/ or data/raw/, which are never committed.
"""
import json
from datetime import UTC, datetime

import pandas as pd

from .config import PRICES, RAW
from .http import get

CHART = "https://query2.finance.yahoo.com/v8/finance/chart/{}"
# Enough for days -250 to +9 and no more: later prices are not part of the plan, so they are not fetched.
FIRST, LAST = datetime(2025, 2, 20, tzinfo=UTC), datetime(2026, 3, 21, tzinfo=UTC)


def chart(ticker: str) -> dict:
    """Yahoo's answer for one ticker: name, daily closes, dividends and splits."""
    path = PRICES / f"{ticker}.json"
    if not path.exists():
        response = get(CHART.format(ticker), gap=2, backoff=30, params={
            "period1": int(FIRST.timestamp()), "period2": int(LAST.timestamp()),
            "interval": "1d", "events": "div,splits",
        })
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(response.text, encoding="utf-8")
    return json.loads(path.read_text(encoding="utf-8"))["chart"]["result"][0]


def adjusted_close(result: dict) -> pd.Series:
    """Closes adjusted for splits and dividends, indexed by New York calendar day."""
    days = pd.to_datetime(result["timestamp"], unit="s", utc=True).tz_convert("America/New_York")
    closes = result["indicators"]["adjclose"][0]["adjclose"]
    series = pd.Series(closes, index=days.tz_localize(None).normalize(), dtype=float)
    if series.index.has_duplicates:
        raise ValueError(f"{result['meta']['symbol']}: two prices for one day")
    return series.dropna()


def load(tickers: list[str]) -> pd.DataFrame:
    """One column per ticker. Rows are the days SPY traded, which define the trading calendar."""
    closes = pd.DataFrame({t: adjusted_close(chart(t)) for t in tickers})
    return closes[closes["SPY"].notna()]


def earnings_release_dates(cik: int, start: str, end: str) -> list[str]:
    """Filing dates of 8-Ks with Item 2.02 (results of operations) between two dates, inclusive."""
    path = RAW / "earnings_8k" / f"{cik}.json"
    if not path.exists():
        recent = get(f"https://data.sec.gov/submissions/CIK{cik:010d}.json").json()["filings"]["recent"]
        if min(recent["filingDate"]) > start:
            raise RuntimeError(f"CIK {cik}: SEC's recent list does not reach back to {start}")
        rows = [{"form": f, "date": d, "items": i}
                for f, d, i in zip(recent["form"], recent["filingDate"], recent["items"])]
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(rows), encoding="utf-8")
    return sorted({r["date"] for r in json.loads(path.read_text(encoding="utf-8"))
                   if r["form"] == "8-K" and "2.02" in r["items"].split(",") and start <= r["date"] <= end})
