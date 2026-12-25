# Chokepoint Exposure Tracker

**[See it live](https://fishman2341.github.io/chokepoint-exposure-tracker/)**

**Result: null.** Companies with higher scores tended to do better in the first five trading days of the 2026 Hormuz closure
(rank correlation 0.55, 40 companies), but not by enough to rule out chance (p = 0.079). Ranking companies by their usual link to
oil prices did as well. See the [results](docs/results.md). The [method](docs/methodology.md) was fixed before any stock
returns were examined.

## What it does

Combines daily ship transit data for maritime chokepoints (Suez, Hormuz and
others) with what public companies disclose about those routes in their SEC
10-K filings, then scores 40 companies' exposure to the 2026 closure of the
Strait of Hormuz. Few filings name the strait, so the score mostly reflects
Gulf operations and dependence on energy and freight prices.

AI models read and coded the filings, using a written [codebook](docs/codebook.md). Every point needs a quote that a script
finds word for word in the filing.

## The question

Does a company's disclosed exposure to a chokepoint help explain how its stock
behaved during a real disruption there?

## Data sources

- [IMF PortWatch](https://portwatch.imf.org/): daily transit calls through maritime chokepoints. Counts miss ships that
  switch off their transponders, so Hormuz figures after March 2026 are a minimum
- [SEC EDGAR](https://www.sec.gov/edgar): 10-K filings
- Yahoo Finance: daily stock prices. Raw price files are not stored in this repository

## Run it

Needs Python 3.11 or newer. The processed data is in the repository, so the tests run without downloading anything.

```
git clone https://github.com/FishMan2341/chokepoint-exposure-tracker
cd chokepoint-exposure-tracker
pip install -e ".[dev]"
pytest
python -m chokepoint.returns    # optional: rerun the returns test, about 2 minutes of downloads
python -m chokepoint.build      # optional: rebuild transits and scores, about 20 minutes of downloads
```

## Layout

| Path | Contents |
| --- | --- |
| `src/chokepoint/` | Python package |
| `tests/` | Tests |
| `data/` | Data files |
| `docs/` | Documentation |
| `site/` | Website. `python site/generator/build.py` rebuilds its pages and data from `data/processed/` |

## License

The code is under the [MIT license](LICENSE). The data is not:

- Ship counts in `data/` and `site/data.json` come from "Sources: UN Global Platform; IMF PortWatch (portwatch.imf.org)" and stay under the
  [IMF's terms](https://www.imf.org/en/about/copyright-and-terms), which ask for attribution and require permission for commercial use.
  Averages, expected levels and disruption flags are this project's own calculations.
- Quotes from 10-K filings belong to the companies that wrote them.

Historical research, not investment advice.
