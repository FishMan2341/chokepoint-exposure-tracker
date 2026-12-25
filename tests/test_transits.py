import numpy as np
import pandas as pd
import pytest

from chokepoint import transits
from chokepoint.config import SERIES

DAYS = pd.date_range("2020-01-01", periods=5 * 365)


def seasonal_traffic(growth=0.0):
    t = np.arange(len(DAYS))
    return pd.Series(100 * (1 + growth * t / 365) * (1 + 0.2 * np.sin(2 * np.pi * t / 364)), index=DAYS)


def raw_rows(days=3):
    rows = []
    for port, (name, _) in SERIES.items():
        for day in range(days):
            rows.append({"date": f"2024-01-0{day + 1}", "portid": port, "portname": name, "n_container": 1, "n_dry_bulk": 2,
                         "n_general_cargo": 3, "n_roro": 4, "n_tanker": 5, "n_total": 15, "capacity": 10.0})
    return rows


def test_season_and_growth_alone_are_not_a_disruption():
    result = transits.add_baseline(seasonal_traffic(growth=0.05))
    assert not result["disrupted"].any()
    assert result["ratio"].dropna().between(0.9, 1.1).all()


def test_collapse_is_flagged_and_a_long_one_does_not_become_normal():
    traffic = seasonal_traffic()
    traffic.iloc[1000:1600] *= 0.3
    result = transits.add_baseline(traffic)
    assert 1000 <= np.flatnonzero(result["disrupted"])[0] <= 1006
    assert result["disrupted"].iloc[1010:1600].all()  # still flagged after more than a year
    assert not result["disrupted"].iloc[1610:].any()


def test_short_dip_is_ignored():
    traffic = seasonal_traffic()
    traffic.iloc[1000:1005] *= 0.3
    assert not transits.add_baseline(traffic)["disrupted"].any()


def test_baseline_uses_past_data_only():
    traffic = seasonal_traffic()
    changed = traffic.copy()
    changed.iloc[1200:] *= 3
    before, after = (transits.add_baseline(s)["expected_7d"].iloc[:1200] for s in (traffic, changed))
    pd.testing.assert_series_equal(before, after)


def test_validation_accepts_good_rows():
    transits.validate(transits.tidy(raw_rows()))


@pytest.mark.parametrize("damage, message", [
    (lambda r: r.pop(1), "gaps"),
    (lambda r: r.append(dict(r[0])), "duplicate"),
    (lambda r: r[0].update(n_total=99), "add up"),
    (lambda r: r[0].update(n_tanker=None), "missing values"),
    (lambda r: r[0].update(portname="Dover Strait"), "different name"),
])
def test_validation_rejects_bad_rows(damage, message):
    rows = raw_rows()
    damage(rows)
    with pytest.raises(ValueError, match=message):
        transits.validate(transits.tidy(rows))
