"""How far a second, blind coder agreed with the coding used in the score.

python -m chokepoint.agreement
"""
import pandas as pd

from .config import PROCESSED, REFERENCE
from .scoring import direction

COLUMNS = ["route", "footprint", "price", "suez_red_sea_route", "panama_route"]


def weighted_kappa(a: pd.Series, b: pd.Series, levels: int = 3) -> float:
    """Cohen's kappa with linear weights: 1 is perfect, 0 is what chance alone would give."""
    observed = (a - b).abs().mean()
    expected = sum(abs(i - j) * (a == i).mean() * (b == j).mean() for i in range(levels) for j in range(levels))
    return 1 - observed / expected if expected else float("nan")


def compare(first: pd.DataFrame, second: pd.DataFrame) -> pd.DataFrame:
    both = first.merge(second, on="ticker", suffixes=("_1", "_2"), validate="one_to_one")
    if len(both) != len(first):
        raise ValueError("The two coders did not cover the same companies")
    rows = [{
        "item": c,
        "agreement": (both[f"{c}_1"] == both[f"{c}_2"]).mean(),
        "weighted_kappa": weighted_kappa(both[f"{c}_1"], both[f"{c}_2"]),
    } for c in COLUMNS]
    second_direction = [direction(f, s) for f, s in zip(both["footprint_2"], both["side"])]
    rows.append({"item": "direction", "agreement": (both["direction"] == second_direction).mean()})
    return pd.DataFrame(rows).round(2)


if __name__ == "__main__":
    scores = pd.read_csv(PROCESSED / "scores.csv", keep_default_na=False)
    print(compare(scores, pd.read_csv(REFERENCE / "second_coder.csv", keep_default_na=False)).to_string(index=False))
