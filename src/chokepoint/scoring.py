"""Exposure score. Three questions worth 0 to 2 each, plus a separate direction. See docs/codebook.md."""
import pandas as pd

from .quotes import quote_problem

PRIMARY = "Hormuz"
CHOKEPOINTS = ("Hormuz", "Suez / Red Sea", "Panama")
QUESTIONS = ("route", "footprint", "price")
SIDES = ("sells", "buys")


def check_evidence(evidence: pd.DataFrame, texts: dict[str, str]) -> None:
    """Reject the whole build if any row breaks the codebook or any quote is not in its filing.

    texts maps ticker -> filing text already passed through quotes.normalize.
    """
    problems = []
    for i, row in enumerate(evidence.to_dict("records"), start=2):  # 2 = first data line in the CSV
        where = f"line {i} ({row['ticker']}, {row['chokepoint']}, {row['question']})"
        if row["ticker"] not in texts:
            problems.append(f"{where}: company is not in the universe")
            continue
        if row["chokepoint"] not in CHOKEPOINTS or row["question"] not in QUESTIONS:
            problems.append(f"{where}: unknown chokepoint or question")
        if row["question"] != "route" and row["chokepoint"] != PRIMARY:
            problems.append(f"{where}: footprint and price are coded for {PRIMARY} only")
        if row["points"] not in (1, 2):
            problems.append(f"{where}: points must be 1 or 2")
        if (row["question"] == "price") != (row["side"] in SIDES):
            problems.append(f"{where}: a side is required for price rows and only for price rows")
        if problem := quote_problem(row["quote"], texts[row["ticker"]]):
            problems.append(f"{where}: quote {problem}")
    if problems:
        raise ValueError("Evidence check failed:\n" + "\n".join(problems))


def price_side(rows: list[dict]) -> str:
    """Side of the strongest price quote. If both sides are equally strong, the answer is 'both'."""
    best = {side: max((r["points"] for r in rows if r["side"] == side), default=0) for side in ("sells", "buys")}
    if best["sells"] == best["buys"]:
        return "both" if best["sells"] else ""
    return max(best, key=best.get)


def direction(footprint: int, side: str) -> str:
    if side == "both" or (side == "sells" and footprint > 0):
        return "mixed"
    if side == "sells":
        return "helped"
    if side == "buys" or footprint > 0:
        return "hurt"
    return "unclear"


def combine(route: int, footprint: int, price: int, side: str) -> dict:
    """The whole score: add the three answers, then attach a direction."""
    magnitude = route + footprint + price
    way = direction(footprint, side)
    return {
        "route": route, "footprint": footprint, "price": price, "price_side": side,
        "magnitude": magnitude,
        "direction": way,
        "signed_score": {"helped": 1, "hurt": -1}.get(way, 0) * magnitude,
        "net_score": {"sells": 1, "buys": -1}.get(side, 0) * price - footprint,
        "disclosure": "named" if route else "indirect" if magnitude else "silent",
    }


def score_company(rows: list[dict]) -> dict:
    """Score one company. With several quotes for one question, the highest level counts."""
    def points(chokepoint: str, question: str) -> int:
        return max((r["points"] for r in rows if (r["chokepoint"], r["question"]) == (chokepoint, question)), default=0)

    return {
        **combine(*(points(PRIMARY, q) for q in QUESTIONS), price_side([r for r in rows if r["question"] == "price"])),
        "suez_red_sea_route": points("Suez / Red Sea", "route"),
        "panama_route": points("Panama", "route"),
    }


def score_all(companies: pd.DataFrame, evidence: pd.DataFrame) -> pd.DataFrame:
    by_ticker = {t: g.to_dict("records") for t, g in evidence.groupby("ticker")}
    return pd.DataFrame([
        {"ticker": c["ticker"], "company": c["company"], "group": c["group"], **score_company(by_ticker.get(c["ticker"], []))}
        for c in companies.to_dict("records")
    ])
