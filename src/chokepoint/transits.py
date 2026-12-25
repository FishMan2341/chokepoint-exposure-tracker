"""Daily ship transits: fetch from IMF PortWatch, validate, build a baseline, flag disruptions."""
import json

import numpy as np
import pandas as pd

from .config import PORTWATCH_URL, PROCESSED, RAW, SERIES
from .http import get

COUNT_COLUMNS = ["n_container", "n_dry_bulk", "n_general_cargo", "n_roro", "n_tanker"]
FIELDS = ["date", "portid", "portname", *COUNT_COLUMNS, "n_total", "capacity"]

DIVERSION = "Diversion route"  # shown for context, never tested for disruption
SMOOTH_DAYS = 7           # trailing mean, removes the weekly pattern
SEASON_HALF_WIDTH = 14    # +/- days around the same date in earlier years
SEASON_YEARS = 3          # look back at most this many years
TREND_DAYS = 90           # recent normal days used to scale for growth
TREND_GAP = 28            # ignore the latest four weeks when measuring the trend
ENTER_RATIO, ENTER_DAYS = 0.70, 14   # disrupted: below 70% of expected for 14 days running
EXIT_RATIO, EXIT_DAYS = 0.85, 28     # over: back above 85% for 28 days running


def fetch(page_size: int = 1000) -> list[dict]:
    """Download only the series we use, one page at a time."""
    ids = ",".join(f"'{p}'" for p in SERIES)
    rows: list[dict] = []
    while True:
        page = get(PORTWATCH_URL, params={
            "where": f"portid IN ({ids})", "outFields": ",".join(FIELDS), "f": "json",
            "orderByFields": "portid,date", "resultOffset": len(rows), "resultRecordCount": page_size,
        }).json()
        if "error" in page:
            raise RuntimeError(f"PortWatch error: {page['error']}")
        rows += [f["attributes"] for f in page["features"]]
        if not page["features"] or not page.get("exceededTransferLimit"):
            return rows


def tidy(rows: list[dict]) -> pd.DataFrame:
    frame = pd.DataFrame(rows)[FIELDS]
    frame["date"] = pd.to_datetime(frame["date"])
    frame["series"] = frame["portid"].map(lambda p: SERIES[p][0])
    frame["corridor"] = frame["portid"].map(lambda p: SERIES[p][1])
    frame = frame.rename(columns={"capacity": "est_trade_tonnes"})
    return frame.sort_values(["series", "date"]).reset_index(drop=True)


def validate(frame: pd.DataFrame) -> None:
    """Stop the build if the source is not what we think it is."""
    problems = []
    mismatched = frame.loc[frame["portname"] != frame["series"], "portname"].unique()
    if len(mismatched):
        problems.append(f"portid now maps to a different name: {list(mismatched)}")
    if missing := {s[0] for s in SERIES.values()} - set(frame["series"]):
        problems.append(f"series missing: {sorted(missing)}")
    if frame.duplicated(["series", "date"]).any():
        problems.append("duplicate series/date rows")
    numbers = frame[[*COUNT_COLUMNS, "n_total", "est_trade_tonnes"]]
    if numbers.isna().any().any():
        problems.append("missing values")
    if (numbers < 0).any().any():
        problems.append("negative values")
    if (frame[COUNT_COLUMNS].sum(axis=1) != frame["n_total"]).any():
        problems.append("ship types do not add up to n_total")
    for name, dates in frame.groupby("series")["date"]:
        if len(dates) != (dates.max() - dates.min()).days + 1:
            problems.append(f"{name}: gaps in the daily calendar")
    if problems:
        raise ValueError("Transit data failed validation: " + "; ".join(problems))


def add_baseline(counts: pd.Series) -> pd.DataFrame:
    """Expected traffic for one daily series, using past data only.

    expected = seasonal level x trend
      seasonal level: median 7-day average within two weeks of the same date in the last 3 years
      trend:          how the last 90 normal days compared with their own seasonal level
    Days already flagged as disrupted are left out of both, so a long closure does not
    quietly become the new normal.
    """
    smooth = counts.rolling(SMOOTH_DAYS).mean().to_numpy()
    n = len(smooth)
    seasonal, expected, ratio = (np.full(n, np.nan) for _ in range(3))
    disrupted = np.zeros(n, dtype=bool)
    active, below, above = False, 0, 0

    for t in range(n):
        window = [
            i for year in range(1, SEASON_YEARS + 1)
            for i in range(t - 364 * year - SEASON_HALF_WIDTH, t - 364 * year + SEASON_HALF_WIDTH + 1)
            if 0 <= i and not disrupted[i] and not np.isnan(smooth[i])
        ]
        if len(window) >= SEASON_HALF_WIDTH:
            seasonal[t] = np.median(smooth[window])
        trend = []
        for i in range(t - TREND_GAP, -1, -1):
            if len(trend) == TREND_DAYS:
                break
            if not disrupted[i] and not np.isnan(seasonal[i]):
                trend.append(smooth[i] / seasonal[i])
        if np.isnan(seasonal[t]) or len(trend) < TREND_DAYS:
            continue
        expected[t] = seasonal[t] * np.median(trend)
        ratio[t] = smooth[t] / expected[t]

        if not active:
            below = below + 1 if ratio[t] < ENTER_RATIO else 0
            if below == ENTER_DAYS:
                active, above = True, 0
                disrupted[t - ENTER_DAYS + 1: t + 1] = True
        else:
            disrupted[t] = True
            above = above + 1 if ratio[t] > EXIT_RATIO else 0
            if above == EXIT_DAYS:
                active, below = False, 0
                disrupted[t - EXIT_DAYS + 1: t + 1] = False

    return pd.DataFrame(
        {"n_total_7d": smooth, "expected_7d": expected, "ratio": ratio, "disrupted": disrupted},
        index=counts.index,
    )


def disruption_spells(daily: pd.DataFrame) -> pd.DataFrame:
    """Collapse the daily flag into one row per spell."""
    spells = []
    for series, group in daily.groupby("series"):
        group = group.sort_values("date")
        spell_id = (group["disrupted"] != group["disrupted"].shift()).cumsum()
        for _, spell in group[group["disrupted"]].groupby(spell_id):
            last = spell["date"].max()
            ongoing = last == group["date"].max()
            spells.append({
                "series": series,
                "start": spell["date"].min().date(),
                "end": "" if ongoing else last.date(),
                "ongoing": ongoing,
                "days": len(spell),
                "mean_ratio": round(spell["ratio"].mean(), 3),
                "min_ratio": round(spell["ratio"].min(), 3),
            })
    return pd.DataFrame(spells).sort_values(["start", "series"]).reset_index(drop=True)


def build(refresh: bool = False) -> tuple[pd.DataFrame, pd.DataFrame]:
    cache = RAW / "portwatch.json"
    if refresh or not cache.exists():
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_text(json.dumps(fetch()), encoding="utf-8")
    frame = tidy(json.loads(cache.read_text(encoding="utf-8")))
    validate(frame)
    parts = []
    for _, group in frame.groupby("series"):
        if group["corridor"].iloc[0] == DIVERSION:
            # Traffic here jumped up and stayed up, which breaks a "normal level" baseline.
            group = group.assign(n_total_7d=group["n_total"].rolling(SMOOTH_DAYS).mean(),
                                 expected_7d=np.nan, ratio=np.nan, disrupted=False)
        else:
            group = group.join(add_baseline(group["n_total"]))
        parts.append(group)
    daily = pd.concat(parts)[[
        "date", "series", "corridor", "n_total", "n_tanker", "n_container", "est_trade_tonnes",
        "n_total_7d", "expected_7d", "ratio", "disrupted",
    ]]
    daily = daily.round({"est_trade_tonnes": 0, "n_total_7d": 2, "expected_7d": 2, "ratio": 3})
    daily["est_trade_tonnes"] = daily["est_trade_tonnes"].astype("int64")
    spells = disruption_spells(daily)
    PROCESSED.mkdir(parents=True, exist_ok=True)
    daily.to_csv(PROCESSED / "transits_daily.csv", index=False)
    spells.to_csv(PROCESSED / "disruptions.csv", index=False)
    return daily, spells
