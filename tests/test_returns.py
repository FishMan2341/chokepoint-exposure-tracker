"""The returns test on made-up data where the right answer is known. No real prices are needed."""
import subprocess

import numpy as np
import pandas as pd
import pytest

from chokepoint import returns as r
from chokepoint.config import PROCESSED, ROOT

DAYS = np.arange(-251, 10)


def simulate(rng, n=40, shared=0.0, exposure=None):
    """Daily returns with known alpha and beta. shared adds a common factor that hits companies by exposure."""
    spy = rng.normal(0, 0.01, len(DAYS))
    beta = rng.uniform(0.5, 1.5, n)
    noise = rng.normal(0, 0.02, (len(DAYS), n))
    if exposure is not None:
        noise += np.outer(rng.normal(0, shared, len(DAYS)), exposure)
    names = [f"C{i:02d}" for i in range(n)]
    stocks = pd.DataFrame(0.001 + np.outer(spy, beta) + noise, index=DAYS, columns=names)
    return stocks, pd.DataFrame({"SPY": spy}, index=DAYS), pd.Series(beta, names)


def abnormal_of(stocks, spy):
    return r.abnormal(stocks, spy, r.fit_normal(stocks, spy))


def test_day_zero_runs_from_friday_close_to_monday_close():
    closes = pd.DataFrame({"A": [100, 110, 99, 99]},
                          index=pd.to_datetime(["2026-02-26", "2026-02-27", "2026-03-02", "2026-03-03"]))
    out = r.daily_returns(closes, "2026-03-02")["A"]
    assert list(out.index) == [-2, -1, 0, 1]
    assert out[0] == pytest.approx(-0.10)


def test_fit_recovers_alpha_and_beta_and_abnormal_return_is_the_leftover():
    stocks, spy, _ = simulate(np.random.default_rng(1), n=2)
    stocks["C00"] = 0.002 + 1.5 * spy["SPY"]
    stocks.loc[0, "C00"] += 0.03
    fits = r.fit_normal(stocks, spy)
    assert fits.loc["C00", "alpha"] == pytest.approx(0.002)
    assert fits.loc["C00", "SPY"] == pytest.approx(1.5)
    assert r.car(r.abnormal(stocks, spy, fits), 0, 4)["C00"] == pytest.approx(0.03)


def test_oil_model_recovers_both_slopes():
    rng = np.random.default_rng(2)
    factors = pd.DataFrame(rng.normal(0, 0.01, (len(DAYS), 2)), index=DAYS, columns=["SPY", "USO"])
    stocks = pd.DataFrame({"A": 0.001 + 0.8 * factors["SPY"] - 0.4 * factors["USO"]})
    assert r.fit_normal(stocks, factors).loc["A"].tolist() == pytest.approx([0.001, 0.8, -0.4])


def test_fit_uses_only_days_minus_250_to_minus_21():
    stocks, spy, _ = simulate(np.random.default_rng(3), n=3)
    changed = stocks.copy()
    changed.loc[-20:] += 5
    changed.loc[-251] = 5
    pd.testing.assert_frame_equal(r.fit_normal(stocks, spy), r.fit_normal(changed, spy))
    changed.loc[-21] = 5
    assert not np.allclose(r.fit_normal(stocks, spy), r.fit_normal(changed, spy))


def test_missing_days():
    stocks, spy, _ = simulate(np.random.default_rng(4), n=3)
    stocks.loc[-250:-220, "C00"] = np.nan  # 31 of 230 missing, below the 200 minimum
    stocks.loc[2, "C01"] = np.nan
    ab = abnormal_of(stocks, spy)
    assert list(ab.columns) == ["C01", "C02"]
    assert list(r.car(ab, 0, 4).index) == ["C02"]


@pytest.mark.parametrize("days, expected", [((0, 0), 230), ((0, 4), 226), ((0, 9), 221), ((-20, -1), 211)])
def test_comparison_windows_stay_inside_the_fit_days(days, expected):
    stocks, spy, _ = simulate(np.random.default_rng(5), n=10)
    out = r.window_test(pd.Series(range(10), stocks.columns), abnormal_of(stocks, spy), days)
    length = days[1] - days[0] + 1
    assert out["n_windows"] == expected
    assert out["ordinary"].index[0] == -250 and out["ordinary"].index[-1] + length - 1 == -21


def test_spearman_gives_ties_average_ranks():
    # ranks 1, 2.5, 2.5, 4 against 1, 2, 3, 4: 4.5 / sqrt(4.5 * 5)
    assert r.spearman(pd.Series([1, 2, 2, 3]), pd.Series([1, 5, 6, 9])) == pytest.approx(4.5 / np.sqrt(22.5))


def test_p_value_counts_windows_by_hand():
    stocks, spy, _ = simulate(np.random.default_rng(6), n=12)
    ab, score = abnormal_of(stocks, spy), pd.Series(range(12), stocks.columns)
    out = r.window_test(score, ab)
    count = sum(abs(r.spearman(score, ab.loc[s:s + 4].sum())) >= abs(out["correlation"]) for s in range(-250, -24))
    assert out["p_value"] == pytest.approx((1 + count) / 227)


def test_planted_link_is_found_and_its_sign_kept():
    stocks, spy, _ = simulate(np.random.default_rng(7))
    score = pd.Series(np.arange(40) % 7 - 3, stocks.columns)
    stocks.loc[0] += 0.05 * score
    out = r.window_test(score, abnormal_of(stocks, spy))
    assert out["correlation"] > 0.7 and out["p_value"] == pytest.approx(1 / 227)
    assert r.window_test(-score, abnormal_of(stocks, spy))["correlation"] == pytest.approx(-out["correlation"])


def test_false_alarm_rate_is_near_five_percent_even_when_the_score_tracks_a_shared_factor():
    """The score lines up with a factor that moves companies together every week, but nothing special happens on day 0."""
    rng = np.random.default_rng(8)
    score = np.arange(40) % 7 - 3
    p = []
    for _ in range(200):
        stocks, spy, _ = simulate(rng, shared=0.005, exposure=score)
        p.append(r.window_test(pd.Series(score, stocks.columns), abnormal_of(stocks, spy))["p_value"])
    assert 0.01 <= np.mean(np.array(p) < 0.05) <= 0.10


def test_within_industry_ignores_a_pure_industry_effect():
    groups = pd.Series(["a"] * 3 + ["b"] * 3 + ["c"] * 3, [f"C{i}" for i in range(9)])
    score = pd.Series([1, 2, 3, -3, -2, -1, 0, 0, 0], groups.index, dtype=float)
    cars = pd.Series([9, 9.1, 9.2, -9, -9.1, -9.2, 50, 60, 70], groups.index)
    # Group a agrees, group b is reversed by the same amounts, group c has equal scores and must be ignored.
    assert r.within_group(groups)(score, cars) == pytest.approx(0)
    assert r.spearman(score[:6], cars[:6]) > 0.7


def test_magnitude_check_is_one_sided_on_absolute_returns():
    stocks, spy, _ = simulate(np.random.default_rng(9))
    size = pd.Series(np.arange(40) % 5, stocks.columns)
    stocks.loc[0] += 0.05 * size * np.where(np.arange(40) % 2, 1, -1)
    out = r.window_test(size, abnormal_of(stocks, spy), size_only=True)
    assert out["sided"] == "one" and out["correlation"] > 0.5 and out["p_value"] < 0.05
    calm = r.window_test(-size, abnormal_of(stocks, spy), size_only=True)
    assert calm["p_value"] > 0.95  # strongly negative is not evidence for the claim


def result(correlation, p_value):
    return {"correlation": correlation, "p_value": p_value}


@pytest.mark.parametrize("main, within, oil, phrase", [
    ((0.3, 0.05), (0.9, 0.01), (0.9, 0.01), "Null result"),
    ((-0.5, 0.01), (0.9, 0.01), (0.9, 0.01), "wrong way"),
    ((0.5, 0.01), (0.5, 0.01), (0.5, 0.01), "beyond industry and oil"),
    ((0.5, 0.01), (0.1, 0.5), (0.5, 0.01), "industry label"),
    ((0.5, 0.01), (0.5, 0.01), (-0.5, 0.01), "ordinary oil sensitivity"),
])
def test_conclusion_uses_the_fixed_wording(main, within, oil, phrase):
    text = r.conclusion(result(*main), result(*within), result(*oil))
    assert phrase in text
    assert ("beyond" in text) == (phrase == "beyond industry and oil")


def test_score_files_are_the_frozen_ones():
    for name in r.FROZEN:
        r.load_frozen(name)


@pytest.fixture(scope="module")
def committed():
    if not (PROCESSED / "returns_tests.csv").exists():
        pytest.skip("run python -m chokepoint.returns first")
    return {n: pd.read_csv(PROCESSED / f"returns_{n}.csv") for n in ("tests", "by_company", "paths", "comparison_windows")}


def test_committed_result_files_agree_with_each_other(committed):
    companies, tests = committed["by_company"], committed["tests"].set_index("test")
    scores = r.load_frozen("scores.csv")
    assert companies["ticker"].tolist() == scores.index.tolist()
    assert companies["signed_score"].tolist() == scores["signed_score"].tolist()
    main = tests.loc["main"]
    assert r.spearman(companies["signed_score"], companies["car_0_4"]) == pytest.approx(main["correlation"], abs=0.002)
    ordinary = committed["comparison_windows"]["main"]
    assert len(ordinary) == 226
    assert (1 + (ordinary.abs() >= abs(main["correlation"])).sum()) / 227 == pytest.approx(main["p_value"], abs=0.005)
    path = committed["paths"].query("group_type == 'direction' and day == 4").set_index("group")["mean_car_from_day_0"]
    pd.testing.assert_series_equal(path.sort_index(), companies.groupby("direction")["car_0_4"].mean(),
                                   check_names=False, atol=2e-4)


def test_no_raw_prices_are_tracked_by_git():
    listing = subprocess.run(["git", "ls-files", "data"], cwd=ROOT, capture_output=True, text=True)
    if listing.returncode:
        pytest.skip("not a git checkout")
    assert not [f for f in listing.stdout.split() if f.startswith(("data/prices", "data/raw"))]
