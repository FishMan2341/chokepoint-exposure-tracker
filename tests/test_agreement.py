import pandas as pd
import pytest

from chokepoint.agreement import weighted_kappa


def test_kappa_is_one_for_identical_codes_and_zero_for_chance():
    a = pd.Series([0, 1, 2, 0, 1, 2])
    assert weighted_kappa(a, a) == 1
    assert weighted_kappa(pd.Series([0, 0, 2, 2]), pd.Series([0, 2, 0, 2])) == pytest.approx(0)
