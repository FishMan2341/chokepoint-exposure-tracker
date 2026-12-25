"""Build site/index.html and site/data.json from data/processed.

    python site/generator/build.py

Every number on the page comes from the CSV files through this script. Edit index.template.html, not index.html.
share.html is the source of share.png (1200x627, screenshot it from a local server).
coast.json holds the coastline and decorative shore tints, clipped from Natural Earth 1:10m land (public domain).
"""
import datetime as dt
import html
import json
import re
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
SITE = HERE.parent
DATA = SITE.parent / "data" / "processed"

NAMES = {
    "XOM": "ExxonMobil", "CVX": "Chevron", "PSX": "Phillips 66", "EOG": "EOG Resources", "OXY": "Occidental Petroleum",
    "DVN": "Devon Energy", "SLB": "SLB", "BKR": "Baker Hughes", "HAL": "Halliburton", "ET": "Energy Transfer",
    "EPD": "Enterprise Products", "OKE": "ONEOK", "LNG": "Cheniere Energy", "VG": "Venture Global", "ATO": "Atmos Energy",
    "MATX": "Matson", "KEX": "Kirby", "TDW": "Tidewater", "INSW": "International Seaways", "PANL": "Pangaea Logistics",
    "GNK": "Genco Shipping", "SMHI": "SEACOR Marine", "DOW": "Dow", "LYB": "LyondellBasell", "LIN": "Linde",
    "MOS": "Mosaic", "CF": "CF Industries", "SMG": "Scotts Miracle-Gro", "DAL": "Delta Air Lines", "UAL": "United Airlines",
    "AAL": "American Airlines", "UPS": "UPS", "FDX": "FedEx", "CHRW": "C.H. Robinson", "NKE": "Nike", "LULU": "lululemon",
    "LEVI": "Levi Strauss", "UNH": "UnitedHealth", "CI": "Cigna", "ELV": "Elevance Health",
}
HOLIDAYS = {dt.date.fromisoformat(d) for d in (
    "2025-04-18 2025-05-26 2025-06-19 2025-07-04 2025-09-01 2025-11-27 2025-12-25 2026-01-01 2026-01-19 2026-02-16").split()}


def trading_days():
    """Trading day number -> date, with day 0 on 2 March 2026. Checked against the dates in the methodology."""
    day, days = dt.date(2025, 3, 3), []
    while day <= dt.date(2026, 3, 13):
        if day.weekday() < 5 and day not in HOLIDAYS:
            days.append(day)
        day += dt.timedelta(1)
    zero = days.index(dt.date(2026, 3, 2))
    out = {i - zero: d for i, d in enumerate(days)}
    assert out[-250] == dt.date(2025, 3, 3) and out[-21] == dt.date(2026, 1, 29) and out[4] == dt.date(2026, 3, 6)
    return out


def num(x, places=3):
    return f"{x:.{places}f}".replace("-", "\u2212")


def pct(x, places=1):
    return f"{'+' if x > 0 else ''}{num(100 * x, places)}%"


def main():
    transits = pd.read_csv(DATA / "transits_daily.csv", parse_dates=["date"])
    spells = pd.read_csv(DATA / "disruptions.csv")
    tests = pd.read_csv(DATA / "returns_tests.csv").drop_duplicates("test").set_index("test")
    windows = pd.read_csv(DATA / "returns_comparison_windows.csv")
    companies = pd.read_csv(DATA / "companies.csv").set_index("ticker")
    scores = pd.read_csv(DATA / "scores.csv", keep_default_na=False)
    returns = pd.read_csv(DATA / "returns_by_company.csv").set_index("ticker")
    evidence = pd.read_csv(DATA / "evidence.csv", keep_default_na=False)

    # Transits
    hormuz = transits[transits.series == "Strait of Hormuz"].set_index("date")
    shown = hormuz["2026-01-01":]
    assert (shown.index.to_series().diff().dropna() == pd.Timedelta(days=1)).all()
    monthly = hormuz.n_total["2026-01-01":].resample("MS").mean()
    last = transits.date.max()
    others = []
    for name in ("Suez Canal", "Bab el-Mandeb Strait", "Panama Canal"):
        s = transits[(transits.series == name) & transits.n_total_7d.notna()].iloc[::7]
        sp = spells[spells.series == name]
        others.append({
            "name": name, "start": str(s.date.iloc[0].date()), "v": [round(v, 1) for v in s.n_total_7d],
            "spell": None if sp.empty else {"start": sp.start.iloc[0], "end": None if sp.ongoing.iloc[0] else sp.end.iloc[0],
                                           "level": round(100 * sp.mean_ratio.iloc[0])}})

    # Ordinary weeks
    days = trading_days()
    m = tests.loc["main"]
    strong = windows.main.abs() >= m.correlation
    assert len(windows) == m.n_windows and strong.sum() == m.n_windows_as_extreme
    assert abs((1 + strong.sum()) / (1 + len(windows)) - m.p_value) < 1e-4
    weeks = [[str(days[r.first_day]), str(days[r.first_day + 4]), round(r.main, 3), int(s)]
             for r, s in zip(windows.itertuples(), strong)]

    # Companies
    rows = []
    for s in scores.itertuples():
        r, c = returns.loc[s.ticker], companies.loc[s.ticker]
        assert r.signed_score == s.signed_score
        rows.append({
            "t": s.ticker, "name": NAMES[s.ticker], "group": s.group.replace("Control: health", "Health"),
            "route": s.route, "footprint": s.footprint, "price": s.price, "side": s.price_side, "mag": s.magnitude,
            "dir": s.direction, "score": s.signed_score, "disc": s.disclosure,
            "car": round(r.car_0_4, 4), "raw": round(r.raw_return_0_4, 4), "earn": bool(r.reported_earnings),
            "filed": c.filing_date, "fy": c.fiscal_year_end, "url": c.filing_url, "copy": c.archive_url,
            "ev": [[e.chokepoint, e.question, e.points, e.side, e.quote]
                   for e in evidence[evidence.ticker == s.ticker].itertuples()]})
    assert len(rows) == m.n_companies
    ranked = returns.car_0_4.rank(ascending=False)

    data = {
        "hormuz": {"start": str(shown.index[0].date()), "n": shown.n_total.tolist(),
                   "exp": [round(v, 1) for v in shown.expected_7d]},
        "monthly": [[f"{d:%B %Y}", round(v, 1)] for d, v in monthly.items()],
        "others": others, "event": round(m.correlation, 3), "weeks": weeks, "companies": rows}
    (SITE / "data.json").write_text(json.dumps(data, separators=(",", ":"), ensure_ascii=False), encoding="utf-8", newline="\n")

    # Page text
    coast = json.loads((HERE / "coast.json").read_text())
    v = {
        "FEB": round(monthly["2026-02-01"]), "MAR": round(monthly["2026-03-01"]),
        "SEP": round(monthly["2026-09-01"]),
        "R": num(m.correlation), "P": num(m.p_value), "N": m.n_companies, "WINDOWS": m.n_windows,
        "STRONG": m.n_windows_as_extreme, "SAME": int((windows.main >= m.correlation).sum()),
        "OPP": int((windows.main <= -m.correlation).sum()),
        "NAMED": {2: "two"}[int((scores.disclosure == "named").sum())],
        "SILENT": {3: "Three"}[int((scores.disclosure == "silent").sum())],
        "ZERO": int((scores.signed_score == 0).sum()),
        "LAST": f"{last.day} {last:%B %Y}",
        "LAND": coast["land"], "SHOAL1": coast["shoal1"], "SHOAL2": coast["shoal2"], "SHOAL3": coast["shoal3"],
        "MERIDIANS": "".join(f'<span style="--d:{d}">{d}\u00b0E</span>' for d in range(50, 65)),
        "OPTIONS": "".join(
            f'<optgroup label="{html.escape(g)}">' + "".join(
                f'<option value="{r["t"]}">{html.escape(r["name"])} ({r["t"]})</option>' for r in rows if r["group"] == g)
            + "</optgroup>" for g in dict.fromkeys(r["group"] for r in rows)),
    }
    for key, test in (("OIL", "oil_rival"), ("WITHIN", "within_industry"), ("BEYOND", "beyond_oil"),
                      ("SECOND", "second_coder")):
        v[f"{key}_R"], v[f"{key}_P"] = num(tests.loc[test].correlation), num(tests.loc[test].p_value, 2)
    for t in returns.index:
        v[f"CAR_{t}"] = pct(returns.car_0_4[t])
        v[f"RANK_{t}"] = {1: "best", 2: "second best", 3: "third best", 4: "fourth best"}.get(int(ranked[t]), "")
        v[f"SCORE_{t}"] = f"{returns.signed_score[t]:+d}".replace("-", "\u2212").replace("+0", "0")
    assert returns.signed_score.max() == returns.signed_score["INSW"]

    for name in ("index", "share"):
        src = (HERE / f"{name}.template.html").read_text(encoding="utf-8")
        page = re.sub(r"\{\{(\w+)\}\}", lambda k: str(v[k.group(1)]), src)
        out = SITE / "index.html" if name == "index" else HERE / "share.html"
        out.write_text(page, encoding="utf-8", newline="\n")
    print("built", len(rows), "companies,", len(weeks), "weeks,", len(shown), "days")


if __name__ == "__main__":
    main()
