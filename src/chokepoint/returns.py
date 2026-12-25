"""The returns test, exactly as fixed in docs/methodology.md: python -m chokepoint.returns

Downloads prices once (about two minutes) into data/prices/, which is never committed. Writes derived results only.
"""
import hashlib

import numpy as np
import pandas as pd

from . import prices
from .config import EVENT_TRADING_DAY, PROCESSED

FIT = (-250, -21)        # days used to learn each company's normal return, and to draw comparison windows
MIN_FIT_DAYS = 200
MAIN = (0, 4)
EARNINGS = ("2026-02-27", "2026-03-06")
CHART = (-20, 9)
# SHA-256 of the files at the git tag method-freeze, with Unix line endings.
FROZEN = {
    "scores.csv": "02a26ae972debe0a09cdc4d57d759324ef99d1d090a184a8b71b128fac418db5",
    "scores_second_coder.csv": "c11cf858c992d15ea66e869c15dc389c87453ca00113eb89818eaccae884c620",
}


# ---- Abnormal returns ---------------------------------------------------------

def daily_returns(closes: pd.DataFrame, day0) -> pd.DataFrame:
    """Close over previous close, minus 1, with rows renumbered so that day0 is 0."""
    returns = closes / closes.shift(1) - 1
    returns.index = np.arange(len(closes)) - closes.index.get_loc(pd.Timestamp(day0))
    return returns


def fit_normal(returns: pd.DataFrame, factors: pd.DataFrame) -> pd.DataFrame:
    """Least-squares alpha and one slope per factor for each company, using the FIT days only."""
    fits = {}
    x_all = factors.loc[FIT[0]:FIT[1]]
    for ticker, y in returns.loc[FIT[0]:FIT[1]].items():
        ok = y.notna() & x_all.notna().all(axis=1)
        if ok.sum() < MIN_FIT_DAYS:
            continue
        x = np.column_stack([np.ones(ok.sum()), x_all[ok]])
        fits[ticker] = np.linalg.lstsq(x, y[ok].to_numpy(), rcond=None)[0]
    return pd.DataFrame(fits, index=["alpha", *factors.columns]).T


def abnormal(returns: pd.DataFrame, factors: pd.DataFrame, fits: pd.DataFrame) -> pd.DataFrame:
    """Actual return minus the return the fit would expect that day."""
    expected = fits["alpha"].to_numpy() + factors.to_numpy() @ fits[factors.columns].T.to_numpy()
    return returns[fits.index] - expected


def car(ab: pd.DataFrame, first: int, last: int) -> pd.Series:
    """Sum of abnormal returns. A company missing any day is left out."""
    window = ab.loc[first:last]
    if len(window) != last - first + 1:
        raise ValueError(f"days {first} to {last} are not all in the data")
    return window.sum(skipna=False).dropna()


# ---- Statistics ---------------------------------------------------------------

def spearman(a: pd.Series, b: pd.Series) -> float:
    """Pearson correlation of average ranks."""
    return float(np.corrcoef(a.rank(), b.rank())[0, 1])


def within_group(groups: pd.Series):
    """Statistic for the within-industry check: Spearman of differences from the group average."""
    def statistic(score: pd.Series, cars: pd.Series) -> float:
        group = groups[score.index]
        use = score.groupby(group).transform("nunique") > 1
        s, c, g = score[use], cars[use], group[use]
        return spearman((s - s.groupby(g).transform("mean")).round(10), (c - c.groupby(g).transform("mean")).round(10))
    return statistic


def window_test(score: pd.Series, ab: pd.DataFrame, days=MAIN, statistic=spearman, size_only=False) -> dict:
    """Statistic in the event window, compared with every window of the same length inside the FIT days.

    size_only uses the absolute CAR and a one-sided p-value (the magnitude check).
    """
    def value(first: int, last: int) -> tuple[float, int]:
        cars = car(ab, first, last)
        cars = cars[cars.index.isin(score.index)]
        return statistic(score[cars.index].astype(float), cars.abs() if size_only else cars), len(cars)

    length = days[1] - days[0] + 1
    observed, n = value(*days)
    starts = range(FIT[0], FIT[1] - length + 2)
    ordinary = pd.Series({s: value(s, s + length - 1)[0] for s in starts})
    if not np.isfinite(observed) or ordinary.isna().any():
        raise ValueError("a correlation is undefined")
    tolerance = 1e-12  # so that equal correlations count as equal despite rounding in the last digit
    extreme = ordinary >= observed - tolerance if size_only else ordinary.abs() >= abs(observed) - tolerance
    return {"n_companies": n, "correlation": observed, "p_value": (1 + extreme.sum()) / (1 + len(ordinary)),
            "sided": "one" if size_only else "two", "n_windows": len(ordinary),
            "n_windows_as_extreme": int(extreme.sum()), "ordinary": ordinary}


def conclusion(main: dict, within: dict, oil: dict) -> str:
    """The fixed wording from the plan."""
    if main["p_value"] >= 0.05:
        return "Null result: no reliable link found"
    if main["correlation"] < 0:
        return "The score pointed the wrong way"

    def passes(check: dict) -> bool:
        return check["correlation"] > 0 and check["p_value"] < 0.05

    claims = ["The score lined up with returns in this event"]
    if passes(within) and passes(oil):
        claims.append("Filings told us something beyond industry and oil sensitivity, in this one event")
    if not passes(within):
        claims.append("The result is consistent with an industry label. "
                      "We cannot say that reading each filing added anything")
    if not passes(oil):
        claims.append("The result is consistent with ordinary oil sensitivity")
    return ". ".join(claims)


# ---- The plan -----------------------------------------------------------------

def run_plan(scores: pd.DataFrame, second: pd.Series, ab: pd.DataFrame, ab_oil: pd.DataFrame,
             gamma: pd.Series, reported: list[str]) -> pd.DataFrame:
    """Every test in the plan, in order. scores is indexed by ticker."""
    signed = scores["signed_score"]
    rows = []

    def add(section: str, test: str, description: str, score=signed, abnormal_returns=ab, days=MAIN, **options):
        rows.append({"section": section, "test": test, "description": description, "first_day": days[0],
                     "last_day": days[1], **window_test(score, abnormal_returns, days, **options)})

    add("main", "main", "Signed score and CAR, days 0 to +4")
    add("key check", "within_industry", "Within industry: differences from the group average",
        statistic=within_group(scores["group"]))
    add("key check", "beyond_oil", "Beyond oil: abnormal returns also adjusted for USO", abnormal_returns=ab_oil)

    add("other", "window_day0", "Day 0 only", days=(0, 0))
    add("other", "window_0_9", "Days 0 to +9", days=(0, 9))
    add("other", "window_m5_4", "Days -5 to +4", days=(-5, 4))
    add("other", "early_reaction", "Early reaction, days -20 to -1", days=(-20, -1))
    add("other", "net_score", "Net score instead of signed score", scores["net_score"])
    add("other", "second_coder", "Second coder's signed scores", second)
    add("other", "before_review", "Scores before the pre-test review (Linde -3)",
        signed.where(signed.index != "LIN", -3))
    domestic_gas = signed.copy()
    domestic_gas[["CF", "ATO"]] = [0, -1]
    add("other", "domestic_gas", "Domestic gas counted (CF Industries 0, Atmos Energy -1)", domestic_gas)
    add("other", "drop_silent", "Without the silent companies", signed[scores["disclosure"] != "silent"])
    add("other", "drop_zero", "Without companies whose signed score is 0", signed[signed != 0])
    for group in scores["group"].unique():
        add("other", "drop_group", f"Without {group}", signed[scores["group"] != group])
    add("other", "oil_rival", "Oil sensitivity (gamma) instead of the score", gamma)
    add("other", "magnitude", "Magnitude and absolute CAR", scores["magnitude"], size_only=True)
    add("other", "drop_earnings", f"Without companies reporting earnings ({', '.join(reported) or 'none'})",
        signed[~signed.index.isin(reported)])
    return pd.DataFrame(rows)


def average_paths(ab: pd.DataFrame, scores: pd.DataFrame) -> pd.DataFrame:
    """Mean cumulative abnormal return by direction and by industry group, for the chart."""
    cumulative = ab.loc[CHART[0]:CHART[1]].cumsum()
    frames = []
    for kind, column in (("direction", "direction"), ("industry", "group")):
        for name, members in scores.groupby(column, sort=False).groups.items():
            mean = cumulative[members].mean(axis=1)
            frames.append(pd.DataFrame({"group_type": kind, "group": name, "n_companies": len(members),
                                        "day": mean.index, "mean_car_from_day_m20": mean.to_numpy(),
                                        "mean_car_from_day_0": (mean - mean[-1]).to_numpy()}))
    return pd.concat(frames, ignore_index=True)


def load_frozen(name: str) -> pd.DataFrame:
    """Read a score file, refusing to run if it is not the one fixed before the test."""
    path = PROCESSED / name
    if hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest() != FROZEN[name]:
        raise RuntimeError(f"{name} differs from the version at the git tag method-freeze")
    return pd.read_csv(path, keep_default_na=False).set_index("ticker")


def main() -> None:
    scores, second = load_frozen("scores.csv"), load_frozen("scores_second_coder.csv")
    returns = daily_returns(prices.load(["SPY", "USO", *scores.index]), EVENT_TRADING_DAY)
    spy, spy_uso, stocks = returns[["SPY"]], returns[["SPY", "USO"]], returns[scores.index]
    fits, fits_oil = fit_normal(stocks, spy), fit_normal(stocks, spy_uso)
    ab, ab_oil = abnormal(stocks, spy, fits), abnormal(stocks, spy_uso, fits_oil)
    if missing := sorted(set(scores.index) - set(car(ab, *MAIN).index)):
        raise RuntimeError(f"No usable prices for {missing}: log them in docs/methodology.md, then drop them here")

    ciks = pd.read_csv(PROCESSED / "companies.csv").set_index("ticker")["cik"]
    reported = [t for t in scores.index if prices.earnings_release_dates(int(ciks[t]), *EARNINGS)]
    tests = run_plan(scores, second["signed_score"], ab, ab_oil, fits_oil["USO"], reported)

    companies = scores[["company", "group", "signed_score", "magnitude", "direction", "disclosure"]].assign(
        car_0_4=car(ab, *MAIN), car_0_4_oil_adjusted=car(ab_oil, *MAIN), car_day0=car(ab, 0, 0), car_0_9=car(ab, 0, 9),
        car_m5_4=car(ab, -5, 4), car_m20_m1=car(ab, -20, -1),
        raw_return_0_4=(1 + stocks.loc[0:4]).prod() - 1, beta_spy=fits["SPY"], gamma_uso=fits_oil["USO"],
        reported_earnings=scores.index.isin(reported))
    companies.round(4).to_csv(PROCESSED / "returns_by_company.csv", lineterminator="\n")
    average_paths(ab, scores).round(4).to_csv(PROCESSED / "returns_paths.csv", index=False, lineterminator="\n")
    tests.drop(columns="ordinary").round(4).to_csv(PROCESSED / "returns_tests.csv", index=False, lineterminator="\n")
    key = tests.set_index("test").loc[["main", "within_industry", "beyond_oil"]]
    windows = pd.DataFrame({test: key.loc[test, "ordinary"] for test in key.index}).rename_axis("first_day")
    windows.round(4).to_csv(PROCESSED / "returns_comparison_windows.csv", lineterminator="\n")

    print(tests.drop(columns=["ordinary", "section"]).round(4).to_string(index=False))
    print("\nConclusion:", conclusion(*key.to_dict("index").values()))


if __name__ == "__main__":
    main()
